<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>RYAN Store - Reports</title>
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
      <h1 class="page-title">Reports</h1>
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

    <main class="page-content" id="reportsPage">
      <div class="page-header">
        <div><h2>Reports</h2><p class="text-muted mb-0">Analyze your store's performance.</p></div>
        <div class="btn-group" role="group">
          <button class="btn btn-outline-primary active" data-range="daily">Daily</button>
          <button class="btn btn-outline-primary" data-range="weekly">Weekly</button>
          <button class="btn btn-outline-primary" data-range="monthly">Monthly</button>
          <button class="btn btn-outline-primary" data-range="yearly">Yearly</button>
        </div>
      </div>

      <div class="row g-3 stat-cards-row">
        <div class="col-6 col-lg-3"><div class="card stat-card"><div class="stat-icon bg-blue"><i class="bi bi-cash-stack"></i></div><div class="stat-info"><h3 id="repTotalSales">₱0.00</h3><p>Total Sales</p></div></div></div>
        <div class="col-6 col-lg-3"><div class="card stat-card"><div class="stat-icon bg-green"><i class="bi bi-receipt"></i></div><div class="stat-info"><h3 id="repTransactions">0</h3><p>Transactions</p></div></div></div>
        <div class="col-6 col-lg-3"><div class="card stat-card"><div class="stat-icon bg-orange"><i class="bi bi-box-seam"></i></div><div class="stat-info"><h3 id="repItemsSold">0</h3><p>Items Sold</p></div></div></div>
        <div class="col-6 col-lg-3"><div class="card stat-card"><div class="stat-icon bg-purple"><i class="bi bi-graph-up-arrow"></i></div><div class="stat-info"><h3 id="repAvgSale">₱0.00</h3><p>Average Sale</p></div></div></div>
      </div>

      <div class="row g-3">
        <div class="col-lg-7">
          <div class="card">
            <div class="card-header-custom"><h5><i class="bi bi-bar-chart"></i> Sales Trend</h5></div>
            <canvas id="reportsChart" height="260"></canvas>
          </div>
        </div>
        <div class="col-lg-5">
          <div class="card">
            <div class="card-header-custom"><h5><i class="bi bi-exclamation-triangle text-warning"></i> Low Stock Report</h5></div>
            <div class="table-responsive">
              <table class="table table-sm" id="reportLowStockTable">
                <thead><tr><th>Product</th><th>Stock</th><th>Status</th></tr></thead>
                <tbody></tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-header-custom">
          <h5><i class="bi bi-table"></i> Transaction History</h5>
          <button class="btn btn-sm btn-outline-primary" id="btnPrintReport"><i class="bi bi-printer"></i> Print</button>
        </div>
        <div class="table-responsive">
          <table class="table table-hover" id="reportTransactionsTable">
            <thead><tr><th>Sale ID</th><th>Date</th><th>Customer</th><th>Items</th><th>Cashier</th><th>Payment</th><th>Total</th><th>Status</th><th class="admin-only">Actions</th></tr></thead>
            <tbody></tbody>
          </table>
        </div>
      </div>
    </main>
  </div>
</div>

<div class="modal fade" id="voidSaleModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <form id="voidSaleForm">
        <div class="modal-header">
          <h5 class="modal-title text-danger">Void sale <span id="voidSaleCode"></span></h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <input type="hidden" id="voidSaleId">
          <p>Voiding retains the sale record and restores its stock. This action is recorded in the audit log.</p>
          <label for="voidSaleReason" class="form-label">Reason (8-500 characters)</label>
          <textarea class="form-control" id="voidSaleReason" minlength="8" maxlength="500" required></textarea>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-light" data-bs-dismiss="modal">Cancel</button>
          <button type="submit" class="btn btn-danger" id="btnConfirmVoidSale">Void sale</button>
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
