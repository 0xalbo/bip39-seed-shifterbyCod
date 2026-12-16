// A03 / B02. One guard per Restore or Explore form. Never retain addresses,
// passphrases or derivation inputs in the guard, even after a failed check.
function referenceGuard() {
    let required = 0;
    let requireTrusted = false;
    return {
        get blocked() { return required > 0; },
        compare(rows, references, source) {
            const count = references.length;
            const trusted = source === "trusted";
            const matches = references.map((value, index) => value === rows[index]?.address);
            const mismatch = matches.includes(false);
            if (mismatch) {
                required = Math.max(required, count);
                requireTrusted ||= trusted;
            } else if (count >= required && (!requireTrusted || trusted)) {
                required = 0;
                requireTrusted = false;
            }

            const labels = rows.map((row, index) => {
                if (index >= count) return "Unchecked";
                if (!matches[index]) return "Mismatch";
                return trusted ? "Match" : "Rehearsal match";
            });
            const summary = document.createElement("p");
            summary.dataset.checked = String(count);
            summary.setAttribute("role", required ? "alert" : "status");
            if (required) {
                summary.dataset.referenceState = mismatch ? "mismatch" : "pending";
                summary.className = "warning";
                const reason = mismatch
                    ? "Full address mismatch. Stop and check the backup, passphrase, network and paths."
                    : "An earlier mismatch is unresolved.";
                const kind = requireTrusted ? "independently trusted " : "";
                const retry = required === 1
                    ? "Compare one " + kind + "address at its recorded path."
                    : "Compare two " + kind + "addresses at consecutive paths together. " +
                      "Separate checks cannot resolve a failed pair.";
                summary.textContent = reason + " Exports and reveals are unavailable. " + retry;
            } else if (!count) {
                summary.dataset.referenceState = "unverified";
                summary.textContent = "No references supplied. Valid structure, wallet identity unverified.";
            } else if (!trusted) {
                summary.dataset.referenceState = "rehearsal";
                summary.textContent = "Rehearsal match only. Wallet identity is not independently verified.";
            } else if (count === 1) {
                summary.dataset.referenceState = "partial";
                summary.textContent = "Partial check. One address matches. Compare a second recorded address at its exact path.";
            } else {
                summary.dataset.referenceState = "matched";
                summary.className = "success";
                summary.textContent = "Two addresses match. Confirm the network and the source of your records independently.";
            }
            const unit = rows.length === 1 ? "address" : "addresses";
            summary.textContent += " Compared " + count + " of " + rows.length + " displayed " + unit + ".";
            return { summary, labels };
        }
    };
}

function displayComparison(panel, rows, references, source, guard, element, details) {
    const comparison = source ? guard.compare(rows, references, source) : null;
    if (comparison) panel.append(comparison.summary);
    rows.forEach((row, index) => {
        const item = element("div", "address",
            element("code", "", row.path), element("strong", "", row.address));
        if (comparison) item.append(element("p", "comparison", comparison.labels[index]));
        if (!guard.blocked) item.append(details(row));
        panel.append(item);
    });
}
