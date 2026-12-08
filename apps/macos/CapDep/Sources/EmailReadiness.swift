import Foundation

struct EmailReadiness: Decodable, Equatable {
    struct Repair: Decodable, Equatable, Identifiable {
        let id: String
        let label: String
        let kind: String
    }

    struct Check: Decodable, Equatable, Identifiable {
        let id: String
        let title: String
        let status: String
        let detail: String
        let observedAt: String?
        let actions: [Repair]

        enum CodingKeys: String, CodingKey {
            case id, title, status, detail, actions
            case observedAt = "observed_at"
        }

        var statusLabel: String {
            switch status {
            case "configured": return "Configured"
            case "verified": return "Observed read"
            case "scope_available": return "Scoped access available"
            case "available": return "Available"
            case "enrolled_unverified": return "Enrolled; authentication unverified"
            case "not_required": return "Not required for ordinary reviews"
            case "missing_credentials": return "Credentials missing"
            case "missing_scope": return "Read access missing"
            case "missing_helper": return "Approval helper missing"
            case "disconnected": return "Disconnected"
            case "unreachable": return "Provider unavailable"
            case "expired": return "Expired"
            case "revoked": return "Revoked"
            case "stale": return "Evidence is stale"
            case "unsupported": return "Unsupported"
            case "changed": return "Helper changed"
            case "unavailable": return "Unavailable"
            case "unconfigured": return "Account missing"
            default: return "Unverified"
            }
        }
    }

    let sessionID: String?
    let readyToRead: Bool
    let readyToDraft: Bool
    let effectState: String
    let smtpReadiness: String
    let credentialValidity: String
    let recipientDelivery: String
    let checks: [Check]

    enum CodingKeys: String, CodingKey {
        case checks
        case sessionID = "session_id"
        case readyToRead = "ready_to_read"
        case readyToDraft = "ready_to_draft"
        case effectState = "effect_state"
        case smtpReadiness = "smtp_readiness"
        case credentialValidity = "credential_validity"
        case recipientDelivery = "recipient_delivery"
    }

    var summary: String {
        if readyToDraft { return "Read evidence and reply prerequisites are available." }
        if readyToRead { return "Read prerequisites are available; reply setup needs attention." }
        return "Email prerequisites need attention or fresh evidence."
    }
}
