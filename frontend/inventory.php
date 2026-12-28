<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>RYAN Store - Inventory</title>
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
      <h1 class="page-title">Inventory</h1>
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

    <main class="page-content" id="inventoryPage">
      <div class="page-header"><div><h2>Inventory</h2><p class="text-muted mb-0">Monitor your stock levels in real-time.</p></div></div>

      <div class="row g-3 stat-cards-row">
        <div class="col-6 col-lg-3"><div class="card stat-card"><div class="stat-icon bg-blue"><i class="bi bi-boxes"></i></div><div class="stat-info"><h3 id="invTotalItems">0</h3><p>Total Items</p></div></div></div>
        <div class="col-6 col-lg-3"><div class="card stat-card"><div class="stat-icon bg-green"><i class="bi bi-check-circle"></i></div><div class="stat-info"><h3 id="invAvailable">0</h3><p>Available</p></div></div></div>
        <div class="col-6 col-lg-3"><div class="card stat-card"><div class="stat-icon bg-orange"><i class="bi bi-exclamation-triangle"></i></div><div class="stat-info"><h3 id="invLowStock">0</h3><p>Low Stock</p></div></div></div>
        <div class="col-6 col-lg-3"><div class="card stat-card"><div class="stat-icon bg-red"><i class="bi bi-x-circle"></i></div><div class="stat-info"><h3 id="invOutOfStock">0</h3><p>Out of Stock</p></div></div></div>
      </div>

      <div class="card filter-card">
        <div class="row g-2">
          <div class="col-md-6"><div class="search-box"><i class="bi bi-search"></i><input type="text" id="inventorySearch" placeholder="Search inventory..."></div></div>
          <div class="col-md-6">
            <select class="form-select" id="inventoryStatusFilter">
              <option value="">All Status</option>
              <option value="Available">Available</option>
              <option value="Low Stock">Low Stock</option>
              <option value="Out of Stock">Out of Stock</option>
            </select>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="table-responsive">
          <table class="table table-hover align-middle" id="inventoryTable">
            <thead><tr><th>#</th><th>Product</th><th>Category</th><th>Current Stock</th><th>Unit Price</th><th>Stock Value</th><th>Status</th><th class="admin-only">Batches</th></tr></thead>
            <tbody></tbody>
          </table>
        </div>
      </div>
    </main>
  </div>
</div>

<div class="modal fade" id="receiveBatchModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <form id="receiveBatchForm">
        <div class="modal-header">
          <h5 class="modal-title">Receive stock batch</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <input type="hidden" id="receiveBatchProductId">
          <p>Product: <strong id="receiveBatchProductName"></strong></p>
          <div class="mb-3"><label class="form-label" for="receiveBatchCode">Batch number</label><input class="form-control" id="receiveBatchCode" maxlength="80" required></div>
          <div class="mb-3"><label class="form-label" for="receiveBatchQuantity">Quantity received</label><input class="form-control" type="number" id="receiveBatchQuantity" min="1" step="1" required></div>
          <div class="mb-3"><label class="form-label" for="receiveBatchDate">Received date</label><input class="form-control" type="date" id="receiveBatchDate" required></div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-light" data-bs-dismiss="modal">Cancel</button>
          <button type="submit" class="btn btn-primary-custom">Receive batch</button>
        </div>
      </form>
    </div>
  </div>
</div>

<div class="modal fade" id="stockBatchesModal" tabindex="-1">
  <div class="modal-dialog modal-lg">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title">Stock batches — <span id="stockBatchesProductName"></span></h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
      </div>
      <div class="modal-body table-responsive">
        <table class="table table-sm align-middle">
          <thead><tr><th>Batch</th><th>Received</th><th>Received qty</th><th>Remaining</th></tr></thead>
          <tbody id="stockBatchesTableBody"></tbody>
        </table>
      </div>
    </div>
  </div>
</div>

<script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script src="js/script.js?v=<?php echo filemtime(__DIR__ . '/js/script.js'); ?>"></script>
</body>
</html>
