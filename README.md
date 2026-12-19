# This Runbook Lied

A desktop utility for investigating missing files and directories from a single incident ticket. It reads the runbook locally and never runs commands from it.

## Get the app

Check [Releases](https://github.com/RudraRM/This-Runbook-Lied/releases) for macOS-Silicon.zip, macOS-Intel.zip, Windows-x64.zip or Linux-x64.zip. Extract the archive, then open This Runbook Lied. Builds are unsigned. Platform security settings may block launch. Linux needs a graphical desktop and executable permissions.

If no release is listed, check [Desktop builds](https://github.com/RudraRM/This-Runbook-Lied/actions/workflows/desktop.yml). Maintainers can select **Run workflow** on main. All four jobs must pass before publication.

## Try a repair

Save the following as a plain UTF-8 text file and open it in the app.

    Incident INC-204
    HTTP 404
    GET /help.html
    Runbook step: verify the deployed help page.

1. Choose an empty test folder as the affected web root.
2. Select a trusted copy of help.html from a different folder.
3. Review the destination and backup. Reset to cancel or approve and confirm to restore.
4. Inspect the session overview. The app compares the written bytes with the backup. Test the website separately.

For an empty directory repair, use this ticket instead.

    Ticket 108
    Missing directory
    Path: reports

## Scope

One ticket per file (2 MiB maximum). Include Ticket, Incident or an INC number and one Path line or GET path. A trailing slash on a web path maps to index.html. Parent folders must already exist. Use simple names without spaces. Backups must match the target name and be at most 32 MiB.

Use trusted, stable folders only. Files are created with default permissions. Ownership and metadata are not restored. Existing targets, unsupported incidents and ambiguous paths stop the repair. No remote administration, HTTP probes, PDF extraction or general-purpose script execution.

## Development

Use Python 3.12 with Tk. Run `python -m unittest -v` and `python app.py`. The Desktop workflow packages the app with PyInstaller and checks the bundled parser before archiving.
