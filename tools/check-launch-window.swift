import AppKit
import CoreGraphics
import Foundation

struct CheckFailure: LocalizedError {
    let errorDescription: String?
    init(_ message: String) { errorDescription = message }
}

func hasVisibleWindow(pid: pid_t) -> Bool {
    guard let windows = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] else { return false }
    return windows.contains { window in
        guard (window[kCGWindowOwnerPID as String] as? NSNumber)?.int32Value == pid,
              window[kCGWindowLayer as String] as? Int == 0,
              let bounds = window[kCGWindowBounds as String] as? [String: CGFloat],
              let width = bounds["Width"], let height = bounds["Height"] else { return false }
        return width >= 600 && height >= 400
    }
}

@MainActor
func stop(_ app: NSRunningApplication) async {
    guard !app.isTerminated else { return }
    _ = app.terminate()
    for attempt in 0..<48 where !app.isTerminated {
        if attempt == 40 { _ = app.forceTerminate() }
        try? await Task.sleep(nanoseconds: 250_000_000)
    }
}

// Query only this exact PID's launcher-startup category. The time comparison
// also excludes a historical process that macOS assigned the same PID.
func startupMessages(pid: pid_t, since: Date) throws -> Set<String> {
    let clock = DateFormatter()
    clock.locale = Locale(identifier: "en_US_POSIX")
    clock.dateFormat = "yyyy-MM-dd HH:mm:ss"
    let process = Process()
    process.executableURL = URL(fileURLWithPath: "/usr/bin/log")
    process.arguments = ["show", "--style", "ndjson", "--start", clock.string(from: since),
                         "--predicate", "processIdentifier == \(pid) AND subsystem == 'com.wehnit.wehnixlauncher' AND category == 'Startup'"]
    let output = Pipe()
    process.standardOutput = output
    try process.run()
    let data = output.fileHandleForReading.readDataToEndOfFile()
    process.waitUntilExit()
    guard process.terminationStatus == 0 else { throw CocoaError(.fileReadUnknown) }
    clock.dateFormat = "yyyy-MM-dd HH:mm:ss.SSSSSSZ"
    return try Set(data.split(separator: 0x0a).compactMap { line -> String? in
        guard let entry = try JSONSerialization.jsonObject(with: Data(line)) as? [String: Any],
              entry["processID"] as? Int == Int(pid),
              let value = entry["timestamp"] as? String, let stamp = clock.date(from: value), stamp >= since,
              let message = entry["eventMessage"] as? String else { return nil }
        return message
    })
}

@MainActor
func observeWindow(_ app: NSRunningApplication, bundle: URL, cache: URL?, expected: Set<String>, since: Date) async throws {
    guard app.bundleURL?.standardizedFileURL == bundle.standardizedFileURL else {
        throw CheckFailure("Launch Services started a different application.")
    }
    let deadline = Date().addingTimeInterval(cache != nil || !expected.isEmpty ? 180 : 90)
    var firstVisible: Date?
    var queried = Date.distantPast
    var events = Set<String>()
    while Date() < deadline {
        guard !app.isTerminated else { throw CheckFailure("The launcher exited before the startup check finished.") }
        if hasVisibleWindow(pid: app.processIdentifier) {
            if let firstVisible, Date().timeIntervalSince(firstVisible) >= 15,
               cache.map({ FileManager.default.fileExists(atPath: $0.path) }) ?? true {
                if !expected.isSubset(of: events), Date().timeIntervalSince(queried) >= 3 {
                    queried = Date()
                    events.formUnion(try startupMessages(pid: app.processIdentifier, since: since))
                }
                if expected.isSubset(of: events) {
                    print("Verified visible window and \(expected.count) required startup event(s) from PID \(app.processIdentifier).")
                    return
                }
            }
            if firstVisible == nil { firstVisible = Date() }
        } else { firstVisible = nil }
        try await Task.sleep(nanoseconds: 500_000_000)
    }
    throw CheckFailure("Launcher PID \(app.processIdentifier) did not reach the expected visible state. Missing events: \(expected.subtracting(events).sorted()).")
}

do {
    let options = Array(CommandLine.arguments.dropFirst(2))
    guard CommandLine.arguments.count >= 2, options.count <= 2 else { throw CheckFailure("Pass an app bundle and optional cache/status requirement.") }
    let cache = options.first(where: { !$0.hasPrefix("--") }).map { URL(fileURLWithPath: $0, isDirectory: true) }
    let flags = options.filter { $0.hasPrefix("--") }
    guard flags.count <= 1, options.count == flags.count + (cache == nil ? 0 : 1) else { throw CheckFailure("Unexpected launch-check options.") }
    var expected = Set<String>()
    if let flag = flags.first {
        switch flag {
        case "--require-clean-setup": expected.insert("Launcher setup ready")
        case "--require-cache-ready":
            guard let cache, cache.lastPathComponent.range(of: "^[0-9a-f]{64}$", options: .regularExpression) != nil else {
                throw CheckFailure("Pass the expected cache catalogue directory.")
            }
            expected.insert("Published release resource cache " + cache.lastPathComponent)
        default: throw CheckFailure("Unknown readiness requirement.")
        }
    }
    let bundle = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
    let configuration = NSWorkspace.OpenConfiguration()
    configuration.createsNewApplicationInstance = true
    let since = Date()
    let app: NSRunningApplication = try await withCheckedThrowingContinuation { continuation in
        NSWorkspace.shared.openApplication(at: bundle, configuration: configuration) { running, error in
            if let running { continuation.resume(returning: running) }
            else { continuation.resume(throwing: error ?? CheckFailure("Launch Services could not start the app.")) }
        }
    }
    do { try await observeWindow(app, bundle: bundle, cache: cache, expected: expected, since: since) }
    catch { await stop(app); throw error }
    await stop(app)
    guard app.isTerminated else { throw CheckFailure("The launcher could not be stopped.") }
} catch {
    FileHandle.standardError.write(Data((error.localizedDescription + "\n").utf8))
    exit(1)
}
