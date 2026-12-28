<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>RYAN Store - Sales / POS</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">
<link rel="stylesheet" href="css/styles.css?v=<?php echo filemtime(__DIR__ . '/css/styles.css'); ?>">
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
      <h1 class="page-title">Sales / POS</h1>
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

    <main class="page-content pos-page" id="salesPage">
      <div class="page-header">
        <div><h2>Sales / POS</h2><p class="text-muted mb-0">Process sales transactions quickly and accurately.</p></div>
        <button type="button" class="btn btn-outline-primary" id="btnPosFocus" aria-pressed="false">
          <i class="bi bi-arrows-fullscreen"></i> Focus POS
        </button>
      </div>

      <div class="row g-3">
        <div class="col-lg-7">
          <div class="card">
            <div class="search-box mb-3"><i class="bi bi-search"></i><input type="text" id="posProductSearch" placeholder="Search product by name..."></div>
            <div class="pos-product-grid" id="posProductGrid"></div>
          </div>
        </div>

        <div class="col-lg-5">
          <div class="card cart-card">
            <div class="card-header-custom"><h5><i class="bi bi-cart3"></i> Shopping Cart</h5></div>
            <div class="mb-3">
              <label class="form-label">Customer</label>
              <select class="form-select" id="posCustomerSelect"><option value="walkin">Walk-in Customer</option></select>
            </div>
            <div class="mb-3">
              <label class="form-label" for="posPaymentMethod">Payment method</label>
              <select class="form-select" id="posPaymentMethod">
                <option value="Cash">Cash</option>
                <option value="Card">Card</option>
                <option value="Mobile Wallet">Mobile Wallet</option>
                <option value="Other">Other</option>
              </select>
            </div>
            <div class="cart-items" id="cartItemsContainer">
              <div class="empty-state" id="cartEmptyState"><i class="bi bi-cart-x"></i><p>Cart is empty</p></div>
              <table class="table table-sm align-middle d-none" id="cartTable">
                <thead><tr><th>Item</th><th>Qty</th><th>Price</th><th></th></tr></thead>
                <tbody id="cartTableBody"></tbody>
              </table>
            </div>
            <div class="cart-summary">
              <div class="d-flex justify-content-between"><span>Subtotal</span><strong id="cartSubtotal">₱0.00</strong></div>
              <div class="d-flex justify-content-between align-items-center my-2">
                <span>Discount (₱)</span>
                <input type="number" id="cartDiscount" class="form-control form-control-sm" style="width:110px" min="0" step="0.01" value="0">
              </div>
              <hr>
              <div class="d-flex justify-content-between total-row"><span>Total</span><strong id="cartTotal">₱0.00</strong></div>
            </div>
            <button class="btn btn-primary-custom w-100 mt-3" id="btnCompleteSale">
              <span class="btn-text"><i class="bi bi-check-circle"></i> Complete Sale</span>
              <span class="spinner-border spinner-border-sm d-none"></span>
            </button>
            <button class="btn btn-outline-danger w-100 mt-2" id="btnClearCart"><i class="bi bi-trash"></i> Clear Cart</button>
          </div>
        </div>
      </div>

      <div class="card" id="posRecentTransactions">
        <div class="card-header-custom"><h5><i class="bi bi-clock-history"></i> Recent Transactions</h5></div>
        <div class="table-responsive">
          <table class="table table-hover" id="posRecentTable">
            <thead><tr><th>Sale ID</th><th>Customer</th><th>Items</th><th>Total</th><th>Payment</th><th>Status</th><th>Cashier</th><th>Date</th><th>Actions</th></tr></thead>
            <tbody></tbody>
          </table>
        </div>
      </div>
    </main>
  </div>
</div>

<div class="modal fade" id="saleDetailsModal" tabindex="-1">
  <div class="modal-dialog modal-lg modal-dialog-centered">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title">Transaction details <span id="saleDetailsCode" class="text-primary"></span></h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
      </div>
      <div class="modal-body">
        <div class="row g-3 mb-3">
          <div class="col-sm-6 col-md-3"><div class="text-muted small">Date</div><strong id="saleDetailsDate"></strong></div>
          <div class="col-sm-6 col-md-3"><div class="text-muted small">Customer</div><strong id="saleDetailsCustomer"></strong></div>
          <div class="col-sm-6 col-md-3"><div class="text-muted small">Cashier</div><strong id="saleDetailsCashier"></strong></div>
          <div class="col-sm-6 col-md-3"><div class="text-muted small">Payment</div><strong id="saleDetailsPayment"></strong></div>
        </div>
        <div class="d-flex align-items-center gap-2 mb-3">
          <span class="text-muted">Status</span>
          <strong id="saleDetailsStatus"></strong>
        </div>
        <div class="table-responsive">
          <table class="table align-middle">
            <thead><tr><th>Product</th><th class="text-center">Qty</th><th class="text-end">Unit Price</th><th class="text-end">Amount</th></tr></thead>
            <tbody id="saleDetailsItems"></tbody>
          </table>
        </div>
        <div class="ms-auto" style="max-width:260px">
          <div class="d-flex justify-content-between mb-2"><span>Subtotal</span><strong id="saleDetailsSubtotal"></strong></div>
          <div class="d-flex justify-content-between mb-2"><span>Discount</span><strong id="saleDetailsDiscount"></strong></div>
          <hr>
          <div class="d-flex justify-content-between fs-5"><span>Total</span><strong id="saleDetailsTotal"></strong></div>
        </div>
        <div id="saleDetailsVoidInfo" class="alert alert-danger d-none mt-3 mb-0"></div>
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-light" data-bs-dismiss="modal">Close</button>
      </div>
    </div>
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

<div class="modal fade" id="confirmSaleModal" tabindex="-1">
  <div class="modal-dialog modal-dialog-centered">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title">Confirm sale</h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
      </div>
      <div class="modal-body">
        <div class="d-flex justify-content-between mb-2"><span>Customer</span><strong id="confirmSaleCustomer"></strong></div>
        <div class="d-flex justify-content-between mb-2"><span>Payment</span><strong id="confirmSalePayment"></strong></div>
        <div class="table-responsive"><table class="table table-sm"><thead><tr><th>Item</th><th>Qty</th><th class="text-end">Amount</th></tr></thead><tbody id="confirmSaleItems"></tbody></table></div>
        <div class="d-flex justify-content-between"><span>Subtotal</span><strong id="confirmSaleSubtotal"></strong></div>
        <div class="d-flex justify-content-between"><span>Discount</span><strong id="confirmSaleDiscount"></strong></div>
        <hr>
        <div class="d-flex justify-content-between fs-5"><span>Total</span><strong id="confirmSaleTotal"></strong></div>
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-light" data-bs-dismiss="modal">Cancel</button>
        <button type="button" class="btn btn-primary-custom" id="btnConfirmSale"><i class="bi bi-check-circle"></i> Confirm and complete</button>
      </div>
    </div>
  </div>
</div>

<!-- Sale Success Modal -->
<div class="modal fade" id="saleSuccessModal" tabindex="-1">
  <div class="modal-dialog modal-dialog-centered">
    <div class="modal-content text-center">
      <div class="modal-body py-5">
        <i class="bi bi-check-circle-fill text-success" style="font-size:4rem;"></i>
        <h4 class="mt-3">Sale Completed!</h4>
        <p class="text-muted mb-1">Transaction ID: <strong id="successSaleId"></strong></p>
        <h3 class="text-primary-custom" id="successSaleTotal">₱0.00</h3>
        <button class="btn btn-outline-primary mt-3" id="btnPrintReceipt"><i class="bi bi-printer"></i> View / print receipt</button>
        <button class="btn btn-light mt-3" data-bs-dismiss="modal">Done</button>
      </div>
    </div>
  </div>
</div>

<script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script src="js/script.js?v=<?php echo filemtime(__DIR__ . '/js/script.js'); ?>"></script>
</body>
</html>
