# GiveLight Drive automation

This standalone Google Apps Script moves completed handoffs into GiveLight's
private Drive folder without giving B2 any access to GiveLight's Drive. The B2
service uploads the original document, a readable text report and a matching
verification JSON to a Cloud Storage staging bucket. A GiveLight-owned script
checks that bucket every minute, copies the files into a private destination
folder, emails a notification and deletes the staged files. Python creates
the report. The script copies the bytes without interpreting the text.

The files in the destination folder are created by the script's account, so
they are owned by GiveLight and use its Drive storage. This is why B2 does not
upload to Drive directly: Google gives service accounts no Drive storage of
their own, so a service account cannot create files in a My Drive folder.

Use a dedicated GiveLight automation account to create and authorize the
script. That account needs access only to the staging bucket and the
destination folder. Notification emails are sent as the authorizing GiveLight
account. Apps Script email, URL fetch and runtime quotas apply, and a handoff
may take up to approximately one minute to process.

## Update an existing project

1. Sign in to [Apps Script](https://script.google.com/) as the GiveLight account
   that owns the scheduled trigger. Open the existing handoff project.
2. In **Editor**, replace the entire contents of `Code.gs` with [Code.gs](./Code.gs)
   and save. Keep the existing manifest, services and Script Properties,
   including pending `HANDOFF_STATE_...` entries.
3. Under **Triggers**, check that `processHandoffs` runs every minute on **Head**.
   An existing Head trigger picks up the saved code. Run `installTrigger` only
   if the trigger needs to be recreated.
4. Install this change before enabling the Python report uploader. Once that
   uploader is live, check the next handoff using the steps below. Older JSON
   without `report_file` still transfers as a two-file case. A leftover text
   file whose JSON has already been removed needs a separate manual copy.

## Staging bucket

The B2 team creates the bucket and sets it on the B2 service as
`GIVELIGHT_HANDOFF_BUCKET`. It must:

- grant the B2 runtime service account **Storage Object Creator** only. B2
  uploads create-only, so it can add a case but never read, replace or delete
  one;
- grant the GiveLight automation account **Storage Object Admin**, to list,
  read and delete the staging objects;
- enforce public access prevention and uniform bucket-level access;
- have soft delete turned off, so deleted cases are not kept;
- delete objects older than 7 days, so nothing stays if the script stops, and a
  document whose JSON never arrived is cleaned up.

Grant no other access. The bucket is the only thing the GiveLight account can
reach in the B2 Cloud project.

## Create the Apps Script project

1. Sign in to the dedicated GiveLight automation account that will own the
   automation.
2. Go to [script.google.com](https://script.google.com/) and select **New
   project**.
3. Give the project a recognizable name, such as `GiveLight Drive Handoff`.
4. Replace the contents of `Code.gs` with this directory's
   [`Code.gs`](./Code.gs).
5. Open **Project Settings**, enable **Show "appsscript.json" manifest file in
   editor**, and replace that file's contents with this directory's
   [`appsscript.json`](./appsscript.json).

The manifest enables the Advanced Drive service v3, used for both My Drive and
Shared Drive destination folders, and requests Cloud Storage access for the
staging bucket. If the first run fails with "Cloud Storage JSON API has not been
used in project …", link the script to a standard Google Cloud project with the
Cloud Storage JSON API and Google Drive API enabled (**Project Settings** →
**Google Cloud Platform (GCP) Project**).

## Configure Script Properties

In **Project Settings**, under **Script Properties**, add:

- `STAGING_BUCKET`: the name of the Cloud Storage staging bucket.
- `DESTINATION_FOLDER_ID`: the ID of GiveLight's private destination folder.
- `NOTIFICATION_EMAILS`: one or more comma-separated notification recipients.
- `NOTIFICATION_SUBJECT` (optional): the email subject. It defaults to
  `GiveLight Drive handoff completed`.

A folder ID is the value after `/folders/` in a Google Drive folder URL. Do not
put credentials or document data in Script Properties.

## Authorize and install the trigger

1. In the Apps Script editor, select `installTrigger` from the function menu.
2. Click **Run**.
3. Review and approve the requested Drive, Cloud Storage, external-request,
   email, and trigger permissions for the GiveLight account. External requests
   are used only to call the Cloud Storage API for the staging bucket.
4. Open **Triggers** in the left sidebar and confirm that `processHandoffs` has
   a time-driven trigger that runs every minute.

Running `installTrigger` again replaces any existing `processHandoffs` triggers
in this project, so it is safe to use when repairing the schedule.

The authorization belongs to the GiveLight account and stays with this script:
B2 never receives a token. Deleting the trigger or the project, or removing the
account's access in its Google Account security settings, stops it at once.

## Test the automation

1. Use a new handoff from Python or stage three sample files with a unique
   shared name stem. Upload `death-certificate-1234.pdf` and a nonempty
   `death-certificate-1234.txt` first, then `death-certificate-1234.json`.
   The JSON must have nonempty `schema_version` and `submitted_at` string
   fields and `"report_file": "death-certificate-1234.txt"` for this example.
   Supported document extensions are `.jpg`, `.jpeg`, `.png`, `.webp`, `.heic`,
   `.heif`, `.pdf`, `.tiff` and `.bin`, matched case-insensitively.
2. Select `processHandoffs` in the Apps Script editor and click **Run**, or wait
   for the scheduled trigger.
3. Confirm that all three files appear in the destination folder, the configured
   recipients receive an email reporting three files and the staging objects
   are gone. Running the function processes other pending handoffs too.

Incomplete cases remain in the bucket for a later run until the bucket's age
rule deletes them. A candidate must have a `death-certificate-` name stem,
exactly one JSON object and one supported document, JSON no larger than 1 MiB,
and a document no larger than 20 MiB. If the JSON declares a report, it must
be the same stem followed by `.txt`, nonempty and no larger than 20 MiB.
A missing report keeps the case pending. The script does not log or email
the contents of any file. These checks
reduce accidental or malformed input, but they do not cryptographically prove
that B2 created the objects. This version does not use a signed manifest or
HMAC, so bucket write access must remain restricted to the B2 service account.

The script processes at most 10 handoffs per invocation. Failures are isolated
per handoff so one bad case does not prevent later cases from running. Each
staging object is pinned by name and generation, and Script Properties record
the destination file IDs, notification status, and cleanup status after each
completed step. A later run resumes pending work before discovering new cases
and avoids repeating steps already recorded as complete. When pending work
exists, each run attempts at most five pending handoffs so at least half of the
batch remains available for newly discovered work. Failed pending handoffs
record only a retry timestamp and are rotated oldest-first on later runs,
preventing one persistent failure from monopolizing the retry capacity.
Cases enter this isolated state before validation, so malformed cases
also rotate instead of repeatedly occupying new-work slots. A permanently
invalid case remains pending until an administrator fixes or removes its
staging objects and removes its `HANDOFF_STATE_...` Script Property.

The script saves every required file to Drive, sends the email, then deletes
the staging objects. It clears retry state only after cleanup completes.
As with any external call followed by a state write, there is a small crash
window after `MailApp` accepts an email but before `notificationSent` is saved;
an interruption in that window can produce a duplicate notification. Similar
interruptions immediately after a Drive create can produce a duplicate file, so
the workflow does not claim perfect exactly-once processing.

The notification contains only the processing timestamp, the number and
types of files saved, and the destination folder
link. It does not include filenames, JSON contents, extracted fields, or the
source document as an attachment.

## Disable or remove the automation

Open **Triggers** in the Apps Script project's left sidebar, locate the
`processHandoffs` trigger, open its actions menu, and select **Delete trigger**.
Deleting the Apps Script project also removes its triggers. Removing the trigger
does not change files that have already been saved or deleted; cases still in
the bucket are deleted by its age rule.
