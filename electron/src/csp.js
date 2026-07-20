/**
 * CSP helpers for Electron session.
 * Restricts renderer to local app + localhost API/WS.
 */

const CSP_HEADER =
  "default-src 'self'; " +
  "script-src 'self'; " +
  "style-src 'self' 'unsafe-inline'; " +
  "img-src 'self' data: blob:; " +
  "font-src 'self' data:; " +
  "connect-src 'self' http://127.0.0.1:* http://localhost:* ws://127.0.0.1:* ws://localhost:*; " +
  "object-src 'none'; " +
  "base-uri 'self'; " +
  "form-action 'self'; " +
  "frame-ancestors 'none'";

function applyContentSecurityPolicy(session) {
  session.webRequest.onHeadersReceived((details, callback) => {
    const headers = { ...details.responseHeaders };
    headers["Content-Security-Policy"] = [CSP_HEADER];
    callback({ responseHeaders: headers });
  });
}

module.exports = {
  CSP_HEADER,
  applyContentSecurityPolicy,
};
