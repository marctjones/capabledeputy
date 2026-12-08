import Foundation
import XCTest
@testable import CapDepMac

final class EmailReadinessTests: XCTestCase {
    private func decode(status: String, ready: Bool = false) throws -> EmailReadiness {
        let payload: [String: Any] = [
            "session_id": NSNull(),
            "ready_to_read": ready,
            "ready_to_draft": ready,
            "effect_state": "review_required",
            "smtp_readiness": "unknown",
            "credential_validity": "unknown",
            "recipient_delivery": "unknown",
            "checks": [[
                "id": "read-access",
                "title": "Observed read access",
                "status": status,
                "detail": "Current access remains unverified.",
                "observed_at": NSNull(),
                "actions": [["id": "email.read", "label": "Read recent email", "kind": "client_navigation"]],
            ]],
        ]
        return try JSONDecoder().decode(EmailReadiness.self, from: JSONSerialization.data(withJSONObject: payload))
    }

    func testReadinessDoesNotTurnPrerequisitesIntoSendOrDeliveryEvidence() throws {
        let readiness = try decode(status: "verified", ready: true)
        XCTAssertTrue(readiness.readyToDraft)
        XCTAssertEqual(readiness.effectState, "review_required")
        XCTAssertEqual(readiness.smtpReadiness, "unknown")
        XCTAssertEqual(readiness.recipientDelivery, "unknown")
        XCTAssertEqual(readiness.checks[0].actions[0].id, "email.read")
        XCTAssertNil(readiness.checks[0].observedAt)
    }

    func testFailureAndMissingPrerequisiteLabelsRemainDistinct() throws {
        let states = ["disconnected", "stale", "expired", "revoked", "unreachable", "unsupported", "missing_helper"]
        var labels = Set<String>()
        for state in states {
            let readiness = try decode(status: state)
            XCTAssertFalse(readiness.readyToRead)
            XCTAssertFalse(readiness.readyToDraft)
            labels.insert(readiness.checks[0].statusLabel)
        }
        XCTAssertEqual(labels.count, states.count)
    }

    func testFutureStatusesFailToUnverifiedPresentation() throws {
        XCTAssertEqual(try decode(status: "unexpected-ready-state").checks[0].statusLabel, "Unverified")
        XCTAssertEqual(try decode(status: "configured").checks[0].statusLabel, "Configured")
        XCTAssertEqual(try decode(status: "enrolled_unverified").checks[0].statusLabel, "Enrolled; authentication unverified")
    }
}
