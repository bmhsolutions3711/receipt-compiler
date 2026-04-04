/**
 * Pine Tree G.C. — Access Control
 * BMH Solutions LLC
 *
 * SETUP INSTRUCTIONS:
 * 1. Go to Google Sheets → create a new sheet
 * 2. Rename Tab 1 to "Whitelist"
 * 3. Row 1: header → type "Email" in cell A1
 * 4. Row 2+: add one email per row (e.g. client@gmail.com)
 * 5. Extensions → Apps Script → paste this entire file → Save
 * 6. Deploy → New deployment → Type: Web App
 *    - Execute as: Me
 *    - Who has access: Anyone
 * 7. Click Deploy → copy the Web App URL
 * 8. Paste that URL into APPS_SCRIPT_URL in all 4 HTML files:
 *    - index.html
 *    - timetracker.html
 *    - summary.html
 *    - time-summary.html
 *
 * TO ADD/REMOVE ACCESS: just edit column A in the Whitelist sheet.
 * No redeploy needed — changes take effect immediately.
 */

function doGet(e) {
  // Allow CORS for GitHub Pages
  const output = ContentService.createTextOutput();
  output.setMimeType(ContentService.MimeType.JSON);

  const action = (e.parameter.action || '').trim();
  const email  = (e.parameter.email  || '').trim().toLowerCase();

  if (action !== 'check' || !email) {
    output.setContent(JSON.stringify({ authorized: false, error: 'Invalid request' }));
    return output;
  }

  try {
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Whitelist');
    if (!sheet) {
      output.setContent(JSON.stringify({ authorized: false, error: 'Whitelist sheet not found' }));
      return output;
    }

    const lastRow = sheet.getLastRow();
    if (lastRow < 2) {
      output.setContent(JSON.stringify({ authorized: false }));
      return output;
    }

    const emails = sheet.getRange(2, 1, lastRow - 1, 1)
      .getValues()
      .flat()
      .map(v => v.toString().trim().toLowerCase())
      .filter(Boolean);

    const authorized = emails.includes(email);
    output.setContent(JSON.stringify({ authorized }));
    return output;

  } catch (err) {
    output.setContent(JSON.stringify({ authorized: false, error: err.message }));
    return output;
  }
}
