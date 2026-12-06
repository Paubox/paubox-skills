# PHI in email: what counts and how to rewrite it

PHI is health information that can identify a person. In email, identity comes almost for free: the recipient address, the name in the greeting, and often the sender's name (for example, "Example Oncology") all identify the person. The question to ask is whether **health information** is attached to that identity.

## Things that turn an email into PHI

- A condition, diagnosis, procedure, test name, or result
- A medication or prescription
- The type of provider or service when it reveals a condition (oncology, behavioral health, fertility, addiction treatment, HIV clinic)
- Appointment details that reveal any of the above
- Identifiers that come with clinical context: MRN, date of birth, insurance member ID, claim numbers
- Billing details that reveal services received

## Rewrites

| Instead of | Write |
| :-- | :-- |
| Subject: `Your MRI results` | Subject: `You have a new message from Example Health` |
| Subject: `Reminder: Dr. Lee, Behavioral Health, Tue 3pm` | Subject: `Appointment reminder`; body: `You have an appointment on Tuesday at 3pm. Details are in the portal.` |
| From name: `Example Fertility Center` | From name: `Example Health` (an umbrella brand), if the organization allows it |
| Attachment `jane_doe_A1C_results.pdf` | `lab-results.pdf`, or better, a portal link |
| `Your prescription for sertraline is ready` | `Your prescription is ready for pickup` |
| Body containing the full results | `Your results are ready. Log in to view them: <portal link>` |

## When the content itself must be in the email

Sometimes the message exists to deliver the information, such as a referral packet to another provider or a visit summary the patient asked for. In that case:

- Send it through an encrypted channel under a BAA (for example, Paubox)
- Keep the subject and file names generic
- Double-check the recipient address; sending to the wrong person is the most common breach
- Don't CC people who don't need it; use BCC for groups so recipients can't see each other

## If PHI went somewhere it shouldn't

Stop the flow, keep the evidence (tracking IDs and timestamps, not the content), and tell the person to involve their privacy officer right away. Whether it's a reportable breach is their decision, not yours.
