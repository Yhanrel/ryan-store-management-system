<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>RYAN Store - Login</title>

<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">
<link rel="stylesheet" href="css/styles.css">
</head>
<body class="login-page">

<div class="login-wrapper">
  <div class="login-card">
    <div class="login-logo-wrap">
      <img src="img/logo.svg" alt="RYAN Store Logo">
      <div class="login-brand-name">RYAN Store</div>
      <div class="login-brand-sub">Store Management System</div>
    </div>

    <div id="loginAlert" class="alert d-none" role="alert"></div>

    <form id="loginForm" novalidate>
      <div class="mb-3">
        <label class="form-label">Username</label>
        <div class="input-group">
          <span class="input-group-text"><i class="bi bi-person"></i></span>
          <input type="text" class="form-control" id="loginUsername" placeholder="Enter your username" autocomplete="username" minlength="3" maxlength="80" required>
        </div>
      </div>

      <div class="mb-3">
        <label class="form-label">Password</label>
        <div class="input-group">
          <span class="input-group-text"><i class="bi bi-lock"></i></span>
          <input type="password" class="form-control" id="loginPassword" placeholder="Enter your password" autocomplete="current-password" maxlength="1024" required>
          <button class="btn btn-outline-secondary" type="button" id="togglePassword" style="border-color:#CFD8E3;">
            <i class="bi bi-eye"></i>
          </button>
        </div>
      </div>

      <div class="d-flex justify-content-between align-items-center mb-3">
        <span class="small text-muted">Sessions expire after 30 minutes of inactivity.</span>
        <a href="#" class="small text-primary-custom fw-semibold" data-bs-toggle="modal" data-bs-target="#forgotPasswordModal">Forgot password?</a>
      </div>

      <button type="submit" class="btn btn-primary-custom w-100" id="btnLogin">
        <span class="btn-text"><i class="bi bi-box-arrow-in-right"></i> Sign In</span>
        <span class="spinner-border spinner-border-sm d-none" role="status"></span>
      </button>
    </form>

    <p class="text-center small mt-3 mb-0">New staff member? <a href="#" data-bs-toggle="modal" data-bs-target="#registerModal">Register an account</a>.</p>

    <p class="text-center text-muted small mt-3 mb-0">&copy; 2026 RYAN Store. All rights reserved.</p>
  </div>
</div>

<div class="modal fade" id="registerModal" tabindex="-1" aria-labelledby="registerModalTitle" aria-hidden="true">
  <div class="modal-dialog modal-dialog-centered">
    <div class="modal-content">
      <form id="registerForm">
        <div class="modal-header">
          <h5 class="modal-title" id="registerModalTitle">Register staff account</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div id="registerAlert" class="alert d-none" role="alert"></div>
          <div class="mb-3">
            <label class="form-label" for="registerFullName">Full name</label>
            <input class="form-control" id="registerFullName" maxlength="150" required>
          </div>
          <div class="mb-3">
            <label class="form-label" for="registerUsername">Username</label>
            <input class="form-control" id="registerUsername" minlength="3" maxlength="80" pattern="[A-Za-z0-9._-]+" autocomplete="username" required>
          </div>
          <div class="mb-3">
            <label class="form-label" for="registerPassword">Password (minimum 12 characters)</label>
            <input class="form-control" id="registerPassword" type="password" minlength="12" maxlength="1024" autocomplete="new-password" required>
          </div>
          <p class="text-muted small mb-0">Self-registered accounts receive Staff access. An administrator can assign other roles.</p>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-light" data-bs-dismiss="modal">Cancel</button>
          <button type="submit" class="btn btn-primary-custom">Create account</button>
        </div>
      </form>
    </div>
  </div>
</div>

<!-- Forgot Password Modal -->
<div class="modal fade" id="forgotPasswordModal" tabindex="-1">
  <div class="modal-dialog modal-dialog-centered">
    <div class="modal-content">
      <form id="forgotPasswordForm">
        <div class="modal-header">
          <h5 class="modal-title"><i class="bi bi-key"></i> Reset Password</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <p class="text-muted small">Enter your username. An administrator will verify your identity and assist with resetting your password.</p>
          <input type="text" class="form-control" id="forgotPasswordInput" placeholder="Username" maxlength="80" required>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-light" data-bs-dismiss="modal">Cancel</button>
          <button type="submit" class="btn btn-primary-custom">Send Request</button>
        </div>
      </form>
    </div>
  </div>
</div>

<script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script src="js/script.js?v=<?php echo filemtime(__DIR__ . '/js/script.js'); ?>"></script>
</body>
</html>
