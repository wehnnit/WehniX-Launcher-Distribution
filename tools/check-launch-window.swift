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

@MainActor
func observeWindow(_ app: NSRunningApplication, bundle: URL) async throws {
    guard app.bundleURL?.standardizedFileURL == bundle.standardizedFileURL else {
        throw CheckFailure("Launch Services started a different application.")
    }
    let deadline = Date().addingTimeInterval(CommandLine.arguments.count == 3 ? 180 : 90)
    var firstVisible: Date?
    while Date() < deadline {
        guard !app.isTerminated else { throw CheckFailure("The launcher exited before the startup check finished.") }
        if hasVisibleWindow(pid: app.processIdentifier) {
            if let firstVisible, Date().timeIntervalSince(firstVisible) >= 15,
               CommandLine.arguments.count == 2 || FileManager.default.fileExists(atPath: CommandLine.arguments[2]) {
                print("Observed the launcher window for 15 seconds on PID \(app.processIdentifier).")
                return
            }
            if firstVisible == nil { firstVisible = Date() }
        } else { firstVisible = nil }
        try await Task.sleep(nanoseconds: 500_000_000)
    }
    throw CheckFailure("The launcher did not keep a visible main window open.")
}

do {
    guard (2...3).contains(CommandLine.arguments.count) else { throw CheckFailure("Pass the installed app bundle path.") }
    let bundle = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
    let configuration = NSWorkspace.OpenConfiguration()
    configuration.createsNewApplicationInstance = true
    let app: NSRunningApplication = try await withCheckedThrowingContinuation { continuation in
        NSWorkspace.shared.openApplication(at: bundle, configuration: configuration) { running, error in
            if let running { continuation.resume(returning: running) }
            else { continuation.resume(throwing: error ?? CheckFailure("Launch Services could not start the app.")) }
        }
    }
    do { try await observeWindow(app, bundle: bundle) }
    catch { await stop(app); throw error }
    await stop(app)
    guard app.isTerminated else { throw CheckFailure("The launcher could not be stopped.") }
} catch {
    FileHandle.standardError.write(Data((error.localizedDescription + "\n").utf8))
    exit(1)
}
