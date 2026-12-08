import SwiftUI

struct EmailReadinessView: View {
    let readiness: EmailReadiness?
    let onRepair: (EmailReadiness.Repair) -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Email readiness").font(.headline)
            if let readiness {
                Text(readiness.summary)
                Text("Every send requires exact review. SMTP acceptance does not prove inbox receipt.")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                ForEach(readiness.checks) { check in
                    VStack(alignment: .leading, spacing: 4) {
                        HStack {
                            Text(check.title).fontWeight(.medium)
                            Spacer()
                            Text(check.statusLabel).foregroundStyle(.secondary)
                        }
                        Text(check.detail).font(.caption)
                        if let timestamp = check.observedAt {
                            Text("Last observed: \(timestamp)")
                                .font(.caption)
                                .foregroundStyle(.secondary)
                        }
                        ForEach(check.actions) { action in
                            Button(action.label) { onRepair(action) }
                                .accessibilityIdentifier("capdep.email.readiness.\(action.id)")
                        }
                    }
                    .accessibilityElement(children: .contain)
                }
            } else {
                Text("Disconnected. Connect to the daemon to inspect email prerequisites.")
                    .foregroundStyle(.secondary)
            }
        }
        .padding()
        .accessibilityIdentifier("capdep.email.readiness")
    }
}
