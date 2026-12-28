<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>RYAN Store - Dashboard</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">
<link rel="stylesheet" href="css/styles.css">
</head>
<body>

<div class="app-wrapper">
  <!-- SIDEBAR -->
  <aside class="sidebar" id="sidebar">
    <div class="sidebar-header">
      <img src="img/logo.svg" class="sidebar-logo" alt="Logo">
      <span class="sidebar-title">RYAN Store</span>
    </div>
    <nav class="sidebar-nav">
      <a href="dashboard.php" class="nav-link" data-page="dashboard"><i class="bi bi-speedometer2"></i><span>Dashboard</span></a>
      <a href="products.php" class="nav-link" data-page="products"><i class="bi bi-box-seam"></i><span>Products</span></a>
      <a href="inventory.php" class="nav-link" data-page="inventory"><i class="bi bi-clipboard-data"></i><span>Inventory</span></a>
      <a href="sales.php" class="nav-link" data-page="sales"><i class="bi bi-cart-check"></i><span>Sales / POS</span></a>
      <a href="customers.php" class="nav-link" data-page="customers"><i class="bi bi-people"></i><span>Customers</span></a>
      <a href="reports.php" class="nav-link" data-page="reports"><i class="bi bi-graph-up"></i><span>Reports</span></a>
      <a href="users.php" class="nav-link" data-page="users"><i class="bi bi-person-gear"></i><span>Users</span></a>
    </nav>
    <div class="sidebar-footer">
      <a href="#" id="logoutBtn" class="nav-link text-danger"><i class="bi bi-box-arrow-right"></i><span>Logout</span></a>
    </div>
  </aside>
  <div class="sidebar-overlay" id="sidebarOverlay"></div>

  <!-- MAIN -->
  <div class="main-content">
    <header class="topbar">
      <button class="btn-toggle-sidebar" id="toggleSidebar"><i class="bi bi-list"></i></button>
      <h1 class="page-title">Dashboard</h1>
      <div class="topbar-right">
        <div class="topbar-search"><i class="bi bi-search"></i><input type="text" placeholder="Search..."></div>
        <div class="dropdown">
          <button class="btn-icon" data-bs-toggle="dropdown"><i class="bi bi-bell"></i><span class="notif-dot"></span></button>
          <ul class="dropdown-menu dropdown-menu-end">
            <li><h6 class="dropdown-header">Notifications</h6></li>
            <li><a class="dropdown-item small" href="#"><i class="bi bi-exclamation-triangle text-warning"></i> Low stock items need attention</a></li>
            <li><a class="dropdown-item small" href="#"><i class="bi bi-cart-check text-success"></i> New sale completed</a></li>
          </ul>
        </div>
        <div class="dropdown">
          <button class="btn-user" data-bs-toggle="dropdown">
            <div class="avatar">A</div>
            <div class="user-info">
              <div class="user-name" id="currentUserName">Admin</div>
              <div class="user-role" id="currentUserRole">Administrator</div>
            </div>
            <i class="bi bi-chevron-down small"></i>
          </button>
          <ul class="dropdown-menu dropdown-menu-end">
            <li><a class="dropdown-item" href="#"><i class="bi bi-person"></i> Profile</a></li>
            <li><hr class="dropdown-divider"></li>
            <li><a class="dropdown-item text-danger" href="#" id="logoutBtn2"><i class="bi bi-box-arrow-right"></i> Logout</a></li>
          </ul>
        </div>
      </div>
    </header>

    <main class="page-content" id="dashboardPage">
      <div class="page-header">
        <div>
          <h2>Dashboard</h2>
          <p class="text-muted mb-0">Welcome back! Here's what's happening in your store today.</p>
        </div>
        <span class="badge-date" id="todayDate"></span>
      </div>

      <div class="row g-3 stat-cards-row">
        <div class="col-6 col-lg-3">
          <div class="card stat-card">
            <div class="stat-icon bg-blue"><i class="bi bi-box-seam"></i></div>
            <div class="stat-info"><h3 id="statTotalProducts">0</h3><p>Total Products</p></div>
          </div>
        </div>
        <div class="col-6 col-lg-3">
          <div class="card stat-card">
            <div class="stat-icon bg-teal"><i class="bi bi-tags"></i></div>
            <div class="stat-info"><h3 id="statProductCategories">0</h3><p>Product Categories</p></div>
          </div>
        </div>
        <div class="col-6 col-lg-3">
          <div class="card stat-card">
            <div class="stat-icon bg-orange"><i class="bi bi-cash-stack"></i></div>
            <div class="stat-info"><h3 id="statTodaySales">₱0.00</h3><p>Today's Sales</p></div>
          </div>
        </div>
        <div class="col-6 col-lg-3">
          <div class="card stat-card">
            <div class="stat-icon bg-purple"><i class="bi bi-people"></i></div>
            <div class="stat-info"><h3 id="statCustomers">0</h3><p>Customers</p></div>
          </div>
        </div>
      </div>

      <div class="row g-3">
        <div class="col-lg-8">
          <div class="card chart-card">
            <div class="card-header-custom"><h5><i class="bi bi-graph-up"></i> Weekly Sales Overview</h5></div>
            <canvas id="salesChart" height="260"></canvas>
          </div>
        </div>
        <div class="col-lg-4">
          <div class="card">
            <div class="card-header-custom"><h5><i class="bi bi-exclamation-triangle text-warning"></i> Low Stock Alerts</h5></div>
            <ul class="list-group list-group-flush" id="lowStockList"></ul>
          </div>
          <div class="card">
            <div class="card-header-custom"><h5><i class="bi bi-trophy text-warning"></i> Top Seller</h5></div>
            <div class="d-flex align-items-center gap-3">
              <div class="stat-icon bg-orange"><i class="bi bi-box-seam"></i></div>
              <div class="min-w-0">
                <div class="fw-semibold text-truncate" id="topSellerName">Loading...</div>
                <div class="text-muted small" id="topSellerQuantity"></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="row g-3">
        <div class="col-lg-8">
          <div class="card">
            <div class="card-header-custom">
              <h5><i class="bi bi-receipt"></i> Recent Transactions</h5>
              <a href="sales.php" class="btn btn-sm btn-outline-primary">View All</a>
            </div>
            <div class="table-responsive">
              <table class="table table-hover" id="recentTransactionsTable">
                <thead><tr><th>Sale ID</th><th>Customer</th><th>Items</th><th>Total</th><th>Date</th></tr></thead>
                <tbody></tbody>
              </table>
            </div>
          </div>
        </div>
        <div class="col-lg-4">
          <div class="card">
            <div class="card-header-custom"><h5><i class="bi bi-lightning-charge"></i> Quick Actions</h5></div>
            <div class="d-grid gap-2">
              <a href="sales.php" class="btn btn-primary-custom"><i class="bi bi-cart-plus"></i> New Sale</a>
              <a href="products.php" class="btn btn-outline-primary"><i class="bi bi-plus-circle"></i> Add Product</a>
              <a href="customers.php" class="btn btn-outline-primary"><i class="bi bi-person-plus"></i> Add Customer</a>
              <a href="reports.php" class="btn btn-outline-primary"><i class="bi bi-file-earmark-bar-graph"></i> View Reports</a>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</div>

<script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script src="js/script.js?v=<?php echo filemtime(__DIR__ . '/js/script.js'); ?>"></script>
</body>
</html>
