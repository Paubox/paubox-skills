# PHI in email

## What counts as PHI

PHI is health information that can identify a person. An email to a patient's address about their care is PHI: the subject line, body, sender name, and attachments all count. For example:

- A condition, diagnosis, procedure, test name, or result
- A medication or prescription, including shipping notices that name it
- The type of provider or service when it reveals a condition (oncology, behavioral health, fertility)
- Appointment details
- Identifiers that come with clinical context: MRN, date of birth, insurance member ID, claim numbers

## Through Paubox: send it

Paubox encrypts the whole message, subject line included, and signs a BAA, so all of these are fine:

| Fine through Paubox | Notes |
| :-- | :-- |
| Subject: `Your MRI results are ready` | A specific subject gets opened |
| Subject: `Your semaglutide has shipped` | Sending patients their own information is permitted |
| Subject: `Reminder: Dr. Lee, Behavioral Health, Tue 3pm` | |
| Attachment: `jane-doe-a1c-results-2026-12-01.pdf` | File names are encrypted with the rest of the message |
| The full results in the body | Minimum necessary doesn't apply when the patient is the recipient |

**Optional preferences, not requirements:** some organizations still choose generic subjects or an umbrella brand name ("Example Health" instead of "Example Fertility Center") because of shared family inboxes or lock-screen previews. Follow their preference if they've stated one. Don't introduce it as a compliance rule.

## Things to flag

- **Wrong recipient risk:** a recipient typed in by hand, autocomplete, a CC list of patients, or a group send without BCC
- **TLS opt-out** (`allowNonTLS` / `allow_non_tls`) on a message that contains PHI
- **A provider other than Paubox,** or a "secure email" product that doesn't encrypt subject lines
- **PHI to a third party that isn't treating the patient,** such as a payer, a vendor, or an employer. Minimum necessary applies there, and so may authorization requirements. Flag it for compliance.
- **PHI used to target marketing,** which may need authorization
- **PHI leaking outside email:** logs, error trackers, analytics, test data, support tickets, AI context without a BAA

## If PHI went somewhere it shouldn't

Stop the flow, keep the evidence (tracking IDs and timestamps, not the content), and tell the person to involve their privacy officer right away. Whether it's a reportable breach is their decision, not yours.
