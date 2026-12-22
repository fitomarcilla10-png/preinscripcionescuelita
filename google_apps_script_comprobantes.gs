const FOLDER_ID = "1JiO8MmKK8t8I-6J4MPUdU3p9_hKfoRCK";

function doPost(e) {
  try {
    const data = JSON.parse(e.postData.contents);
    const bytes = Utilities.base64Decode(data.content);
    const blob = Utilities.newBlob(bytes, data.mimeType || "application/octet-stream", data.fileName);
    const folder = DriveApp.getFolderById(FOLDER_ID);
    const file = folder.createFile(blob);
    file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
    return ContentService
      .createTextOutput(JSON.stringify({ ok: true, url: file.getUrl(), id: file.getId() }))
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService
      .createTextOutput(JSON.stringify({ ok: false, error: err.toString() }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}
