<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>RYAN Store - User Management</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">
<link rel="stylesheet" href="css/styles.css">
</head>
<body>

<div class="app-wrapper">
  <aside class="sidebar" id="sidebar">
    <div class="sidebar-header"><img src="img/logo.svg" class="sidebar-logo" alt="Logo"><span class="sidebar-title">RYAN Store</span></div>
    <nav class="sidebar-nav">
      <a href="dashboard.php" class="nav-link" data-page="dashboard"><i class="bi bi-speedometer2"></i><span>Dashboard</span></a>
      <a href="products.php" class="nav-link" data-page="products"><i class="bi bi-box-seam"></i><span>Products</span></a>
      <a href="inventory.php" class="nav-link" data-page="inventory"><i class="bi bi-clipboard-data"></i><span>Inventory</span></a>
      <a href="sales.php" class="nav-link" data-page="sales"><i class="bi bi-cart-check"></i><span>Sales / POS</span></a>
      <a href="customers.php" class="nav-link" data-page="customers"><i class="bi bi-people"></i><span>Customers</span></a>
      <a href="reports.php" class="nav-link" data-page="reports"><i class="bi bi-graph-up"></i><span>Reports</span></a>
      <a href="users.php" class="nav-link" data-page="users"><i class="bi bi-person-gear"></i><span>Users</span></a>
    </nav>
    <div class="sidebar-footer"><a href="#" id="logoutBtn" class="nav-link text-danger"><i class="bi bi-box-arrow-right"></i><span>Logout</span></a></div>
  </aside>
  <div class="sidebar-overlay" id="sidebarOverlay"></div>

  <div class="main-content">
    <header class="topbar">
      <button class="btn-toggle-sidebar" id="toggleSidebar"><i class="bi bi-list"></i></button>
      <h1 class="page-title">User Management</h1>
      <div class="topbar-right">
        <div class="dropdown">
          <button class="btn-user" data-bs-toggle="dropdown">
            <div class="avatar">A</div>
            <div class="user-info"><div class="user-name" id="currentUserName">Admin</div><div class="user-role" id="currentUserRole">Administrator</div></div>
            <i class="bi bi-chevron-down small"></i>
          </button>
          <ul class="dropdown-menu dropdown-menu-end"><li><a class="dropdown-item text-danger" href="#" id="logoutBtn2"><i class="bi bi-box-arrow-right"></i> Logout</a></li></ul>
        </div>
      </div>
    </header>

    <main class="page-content" id="usersPage">
      <div id="accessDeniedWrap" class="d-none">
        <div class="empty-state">
          <i class="bi bi-shield-lock"></i>
          <h4>Access Denied</h4>
          <p>Only Administrators can manage users. Please contact your store admin.</p>
        </div>
      </div>

      <div id="usersContentWrap">
        <div class="page-header">
          <div><h2>User Management</h2><p class="text-muted mb-0">Manage staff accounts and permissions. Admin access only.</p></div>
          <button class="btn btn-primary-custom" data-bs-toggle="modal" data-bs-target="#userModal" id="btnAddUser"><i class="bi bi-person-plus"></i> Add User</button>
        </div>

        <div class="card mb-3">
          <div class="card-header-custom">
            <h5><i class="bi bi-database-down"></i> System Backup</h5>
          </div>
          <div class="d-flex flex-column flex-md-row align-items-md-center justify-content-between gap-3 p-3">
            <div>
              <strong>Download database backup</strong>
              <p class="text-muted small mb-0">Creates a JSON backup of all RYAN Store database tables and records.</p>
            </div>
            <button class="btn btn-outline-primary flex-shrink-0" type="button" id="btnSystemBackup">
              <span class="btn-text"><i class="bi bi-download"></i> Download Backup</span>
              <span class="spinner-border spinner-border-sm d-none"></span>
            </button>
          </div>
          <hr class="my-0">
          <div class="d-flex flex-column flex-md-row align-items-md-center justify-content-between gap-3 p-3">
            <div>
              <strong>Restore database backup</strong>
              <p class="text-muted small mb-0">Restore a JSON backup created by RYAN Store. This replaces the current database data.</p>
            </div>
            <div class="d-flex align-items-center gap-2 flex-shrink-0">
              <input class="form-control" type="file" id="restoreBackupFile" accept=".json,application/json">
              <button class="btn btn-danger" type="button" id="btnRestoreBackup">
                <i class="bi bi-arrow-counterclockwise"></i> Restore
              </button>
            </div>
          </div>
        </div>

        <div class="card filter-card">
          <div class="row g-2">
            <div class="col-md-6"><div class="search-box"><i class="bi bi-search"></i><input type="text" id="userSearch" placeholder="Search by username..."></div></div>
            <div class="col-md-6">
              <select class="form-select" id="roleFilter">
                <option value="">All Roles</option>
                <option value="Admin">Admin</option>
                <option value="Cashier">Cashier</option>
                <option value="Staff">Staff</option>
              </select>
            </div>
          </div>
        </div>

        <div class="card" id="passwordResetRequestsCard">
          <div class="card-header-custom"><h5><i class="bi bi-key"></i> Password Reset Requests</h5></div>
          <div class="table-responsive">
            <table class="table table-hover align-middle" id="passwordResetRequestsTable">
              <thead><tr><th>Username entered</th><th>Requested</th><th class="text-end">Action</th></tr></thead>
              <tbody></tbody>
            </table>
          </div>
          <div class="empty-state d-none" id="passwordResetRequestsEmpty"><p>No pending password reset requests.</p></div>
        </div>

        <div class="card">
          <div class="table-responsive">
            <table class="table table-hover align-middle" id="usersTable">
              <thead><tr><th>#</th><th>Username</th><th>Full Name</th><th>Role</th><th>Status</th><th>Date Added</th><th class="text-end">Actions</th></tr></thead>
              <tbody></tbody>
            </table>
          </div>
        </div>

        <div class="card">
          <div class="card-header-custom"><h5><i class="bi bi-journal-text"></i> Recent Audit Events</h5></div>
          <div class="table-responsive">
            <table class="table table-hover align-middle" id="auditLogsTable">
              <thead><tr><th>Time</th><th>Actor</th><th>Action</th><th>Record</th></tr></thead>
              <tbody></tbody>
            </table>
          </div>
        </div>
      </div>
    </main>
  </div>
</div>

<div class="modal fade" id="restoreBackupModal" tabindex="-1">
  <div class="modal-dialog modal-dialog-centered">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title text-danger"><i class="bi bi-exclamation-triangle"></i> Restore database backup</h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
      </div>
      <div class="modal-body">
        <p>Restoring <strong id="restoreBackupFilename"></strong> will replace the current RYAN Store database tables and records.</p>
        <p class="text-danger mb-0">Make sure you downloaded and verified a backup first. This action cannot be undone.</p>
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-light" data-bs-dismiss="modal">Cancel</button>
        <button type="button" class="btn btn-danger" id="btnConfirmRestoreBackup">
          <span class="btn-text">Restore backup</span>
          <span class="spinner-border spinner-border-sm d-none"></span>
        </button>
      </div>
    </div>
  </div>
</div>

<!-- Add/Edit User Modal -->
<div class="modal fade" id="userModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <form id="userForm">
        <div class="modal-header">
          <h5 class="modal-title" id="userModalLabel">Add User</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <input type="hidden" id="userId">
          <div class="mb-3">
            <label class="form-label">Full Name</label>
            <input type="text" class="form-control" id="userFullName" required>
          </div>
          <div class="mb-3">
            <label class="form-label">Username</label>
            <input type="text" class="form-control" id="userUsername" minlength="3" maxlength="80" pattern="[A-Za-z0-9._-]+" required>
          </div>
          <div class="mb-3">
            <label class="form-label">Password</label>
            <input type="password" class="form-control" id="userPassword" minlength="12" placeholder="Leave blank to keep current password (edit mode)">
          </div>
          <div class="row">
            <div class="col-6 mb-3">
              <label class="form-label">Role</label>
              <select class="form-select" id="userRole" required>
                <option value="Admin">Admin</option>
                <option value="Cashier">Cashier</option>
                <option value="Staff">Staff</option>
              </select>
            </div>
            <div class="col-6 mb-3">
              <label class="form-label">Status</label>
              <select class="form-select" id="userStatus" required>
                <option value="Active">Active</option>
                <option value="Inactive">Inactive</option>
              </select>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-light" data-bs-dismiss="modal">Cancel</button>
          <button type="submit" class="btn btn-primary-custom" id="btnSaveUser">
            <span class="btn-text">Save User</span>
            <span class="spinner-border spinner-border-sm d-none"></span>
          </button>
        </div>
      </form>
    </div>
  </div>
</div>

<!-- Delete User Modal -->
<div class="modal fade" id="deleteUserModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title text-danger"><i class="bi bi-exclamation-triangle"></i> Confirm Delete</h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
      </div>
      <div class="modal-body">Are you sure you want to deactivate user <strong id="deleteUserName"></strong>? Sales history will be retained.</div>
      <div class="modal-footer">
        <button type="button" class="btn btn-light" data-bs-dismiss="modal">Cancel</button>
        <button type="button" class="btn btn-danger" id="btnConfirmDeleteUser">Deactivate</button>
      </div>
    </div>
  </div>
</div>

<div class="modal fade" id="passwordResetModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <form id="passwordResetForm">
        <div class="modal-header">
          <h5 class="modal-title">Set a new password</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <input type="hidden" id="passwordResetRequestId">
          <p>Verify the requester’s identity before setting a new password. Give the new password to the user through a separate trusted channel.</p>
          <label class="form-label" for="passwordResetNewPassword">New password (minimum 12 characters)</label>
          <input type="password" class="form-control" id="passwordResetNewPassword" minlength="12" autocomplete="new-password" required>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-light" data-bs-dismiss="modal">Cancel</button>
          <button type="submit" class="btn btn-primary-custom">Set password and resolve</button>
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