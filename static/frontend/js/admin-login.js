/* ==========================================================
   De-Wonders Tech — Admin Login JS
   ========================================================== */

// Sketch-only handler: redirect to the dashboard sketch on submit.
// In the real Django build, this becomes a POST to the auth view.
function handleLoginClick() {
  window.location.href = 'admin-dashboard.html';
}
