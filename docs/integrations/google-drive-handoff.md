# GiveLight handoff

The Python handoff uploads the original document, a readable UTF-8 decision
report (`.txt`) and the JSON payload for each case. There is no review queue on
the B2 side — GiveLight's reviewers are the human review — so cases that were
not automatically accepted are uploaded too, marked as needing review.

B2 uploads each case to a Cloud Storage staging bucket. GiveLight's own Apps
Script ([`integrations/givelight-drive-automation`](../../integrations/givelight-drive-automation/README.md))
moves the document, JSON and Python-generated text report into GiveLight's
private Drive folder, emails GiveLight and deletes the staged files.
Update the existing Apps Script before enabling the Python report uploader.
Older cases without `report_file` still transfer as document and JSON pairs.
GiveLight controls Drive access through its automation account.

B2 does not upload to Drive itself because Google gives service accounts no
Drive storage: a service account cannot create files in a My Drive folder, only
in a Shared Drive. Files the script creates belong to GiveLight's account.

## Reading a case

- **Two kinds of case**, by `decision` in the JSON and in the file name:
  - `death-certificate-accepted-<reference>` — cleared automatic acceptance.
  - `death-certificate-needs-review-<reference>` — needs a person to look at it.
    `review_reasons` says why in plain terms (for example, the claimant's
    account and the certificate disagree, or a check could not run), and
    `authenticity` lists which fraud checks ran, flagged or errored.
- **`case_reference`** (e.g. `DC-7F3A-9C21-B4E8`) is also given to the claimant,
  so a case can be found by searching Drive for the number they quote.
- **A JSON file marks a completed upload.** The program uploads the document,
  then the report and finally the JSON. The JSON names the two files in
  `image_file` and `report_file`. A failed report upload stops the handoff
  before the JSON is sent. The claimant is asked to resend on failure.
- **Every verification includes a supplementary text report.** The report
  shares the JSON's filename stem and summarizes only the current case.
  It shows the reference, date, score and whether human review is required.
  Accepted cases get a brief confirmation. Cases needing review list the
  recorded reasons and any specific differences between the claimant's
  account and the certificate. The full JSON retains the detailed evidence
  and `previous_verifications`. The active Firestore session keeps earlier
  successful handoffs in `verification_records` until the session expires
  after 72 hours of inactivity. The report omits the contact fields and
  transcript, but free-text reasons and differences can mention personal
  details. Keep the text file in the same private folder as the JSON.
- **The document is exactly what the claimant sent**, byte for byte. (TIFFs are
  converted to PNG only for Gemini's analysis, never for this upload.)
- `contact_phone` is the claimant's WhatsApp number, international format
  without a leading `+`, so GiveLight can contact the family.
- `config_versions` records the `scoring` and `detector` settings versions that
  produced the verdict.
- Rarely, a network retry can upload the same file twice. Copies share a name
  and belong to the same case.

## Google Cloud setup

1. Create the staging bucket (one per service, e.g. one for staging and one for
   production) with public access prevention, uniform bucket-level access, soft
   delete off, and a lifecycle rule deleting objects older than 7 days. See the
   automation README for why each matters.
2. Grant the Cloud Run runtime service account
   `b2-platform-app-service@b2-platform.iam.gserviceaccount.com`
   **Storage Object Creator** on the bucket, and nothing else. B2 uploads
   create-only (`ifGenerationMatch=0`), so it can add a case but never read,
   replace or delete one. It authenticates through Application Default
   Credentials; do not create or send a service-account JSON key.
3. Grant GiveLight's automation account **Storage Object Admin** on the bucket.
4. Set the bucket name on the service as `GIVELIGHT_HANDOFF_BUCKET`.
5. Have GiveLight set up the Apps Script, then verify that one case lands in
   the bucket and then in GiveLight's folder.

The uploader requests only the
`https://www.googleapis.com/auth/devstorage.read_write` OAuth scope; the
bucket's IAM limits it to creating objects. Store configuration in the
deployment platform; never commit credentials or secret values.

## WhatsApp configuration

The current repository requires:

- `WHATSAPP_TOKEN`: a production system-user access token with
  `whatsapp_business_messaging`, used to retrieve incoming media.
- `WHATSAPP_GRAPH_VERSION`: an optional, non-secret Graph API version override.
- `WEBHOOK_SECRET`: the internal shared secret between the central B2 webhook
  and this service.

If this service later integrates directly with Meta, it will additionally need
the Meta App ID and App Secret, WhatsApp Business Account (WABA) ID, Phone
Number ID, and a separately generated webhook verification token. Grant
`whatsapp_business_management` when account or template administration is
needed. Share secret values only through the approved secret-management
channel; do not send them in chat or commit them to the repository.
