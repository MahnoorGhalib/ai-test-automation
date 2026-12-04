// "Lumen Coffee Roasters" - a FICTIONAL demo shop for end-to-end test practice. No real shop, no real payments.
// State lives in sessionStorage. Add ?v=2 to any URL to switch on a "redesign" that renames some test ids
// (used to demonstrate the self-healing locator).

const PRODUCTS = [
  { id: "p1", name: "Ethiopia Yirgacheffe", price: 14.5, roast: "Light" },
  { id: "p2", name: "Colombia Huila", price: 12.0, roast: "Medium" },
  { id: "p3", name: "Sumatra Mandheling", price: 13.25, roast: "Dark" },
  { id: "p4", name: "House Espresso Blend", price: 11.0, roast: "Dark" },
  { id: "p5", name: "Decaf Brazil Cerrado", price: 12.75, roast: "Medium" },
];
const USERS = { demo: "demo123" }; // fictional test account

const V2 = new URLSearchParams(location.search).get("v") === "2";
const q = (sel) => document.querySelector(sel);
const money = (n) => `${n.toFixed(2)} EUR`;
const keep = (path) => path + (V2 ? (path.includes("?") ? "&v=2" : "?v=2") : "");

const store = {
  get user() { return sessionStorage.getItem("user"); },
  set user(v) { v ? sessionStorage.setItem("user", v) : sessionStorage.removeItem("user"); },
  get cart() { return JSON.parse(sessionStorage.getItem("cart") || "{}"); },
  set cart(v) { sessionStorage.setItem("cart", JSON.stringify(v)); },
};

function requireLogin() {
  if (!store.user) location.href = keep("index.html");
}

function cartCount() {
  return Object.values(store.cart).reduce((a, b) => a + b, 0);
}

function renderHeader() {
  const header = q("#header");
  if (!header) return;
  header.innerHTML = `
    <a class="brand" href="${keep("shop.html")}">☕ Lumen Coffee Roasters <small>(fictional demo)</small></a>
    <nav>
      <a data-testid="cart-link" href="${keep("cart.html")}">Cart (<span data-testid="cart-count">${cartCount()}</span>)</a>
      <button data-testid="logout" class="link">Log out</button>
    </nav>`;
  q('[data-testid="logout"]').onclick = () => { store.user = null; store.cart = {}; location.href = keep("index.html"); };
}

// ---------- login ----------
function initLogin() {
  const button = q("#login-button");
  if (V2) { button.id = "sign-in"; button.dataset.testid = "sign-in-button"; button.textContent = "Sign in"; }
  q("#login-form").onsubmit = (e) => {
    e.preventDefault();
    const user = q("#username").value.trim();
    const pass = q("#password").value;
    const error = q('[data-testid="login-error"]');
    if (!user || !pass) { error.textContent = "Please enter username and password."; return; }
    if (USERS[user] !== pass) { error.textContent = "Wrong username or password."; return; }
    store.user = user;
    location.href = keep("shop.html");
  };
}

// ---------- shop ----------
function initShop() {
  requireLogin();
  renderHeader();
  q('[data-testid="welcome"]').textContent = `Welcome, ${store.user}!`;
  const list = q("#products");
  const draw = (term) => {
    const items = PRODUCTS.filter((p) => p.name.toLowerCase().includes(term.toLowerCase()));
    list.innerHTML = items.map((p) => `
      <article class="card" data-testid="product-${p.id}">
        <h3 data-testid="product-name">${p.name}</h3>
        <p>${p.roast} roast · 250 g</p>
        <p class="price" data-testid="product-price">${money(p.price)}</p>
        <button data-testid="${V2 ? "add-to-cart-" : "add-"}${p.id}" aria-label="Add ${p.name} to cart">Add to cart</button>
      </article>`).join("") || `<p data-testid="no-results">No coffee found for "${term}".</p>`;
    list.querySelectorAll("button").forEach((b) => {
      b.onclick = () => {
        const id = b.closest("article").dataset.testid.replace("product-", "");
        const cart = store.cart;
        cart[id] = (cart[id] || 0) + 1;
        store.cart = cart;
        q('[data-testid="cart-count"]').textContent = cartCount();
        q('[data-testid="toast"]').textContent = `Added ${PRODUCTS.find((p) => p.id === id).name} to your cart.`;
      };
    });
  };
  q('[data-testid="search"]').oninput = (e) => draw(e.target.value);
  draw("");
}

// ---------- cart ----------
function cartTotal() {
  return Object.entries(store.cart).reduce((sum, [id, n]) => sum + PRODUCTS.find((p) => p.id === id).price * n, 0);
}

function initCart() {
  requireLogin();
  renderHeader();
  const body = q("#cart-items");
  const draw = () => {
    const entries = Object.entries(store.cart);
    body.innerHTML = entries.map(([id, n]) => {
      const p = PRODUCTS.find((x) => x.id === id);
      return `<tr data-testid="cart-item">
        <td data-testid="item-name">${p.name}</td><td data-testid="item-qty">${n}</td>
        <td>${money(p.price * n)}</td>
        <td><button data-testid="remove-${id}" class="link">Remove</button></td></tr>`;
    }).join("");
    q('[data-testid="cart-total"]').textContent = money(cartTotal());
    q('[data-testid="empty-cart"]').hidden = entries.length > 0;
    q('[data-testid="checkout"]').disabled = entries.length === 0;
    q('[data-testid="cart-count"]').textContent = cartCount();
    body.querySelectorAll("button").forEach((b) => {
      b.onclick = () => { const c = store.cart; delete c[b.dataset.testid.replace("remove-", "")]; store.cart = c; draw(); };
    });
  };
  q('[data-testid="checkout"]').onclick = () => { location.href = keep("checkout.html"); };
  draw();
}

// ---------- checkout ----------
function initCheckout() {
  requireLogin();
  renderHeader();
  q('[data-testid="checkout-total"]').textContent = money(cartTotal());
  q("#checkout-form").onsubmit = (e) => {
    e.preventDefault();
    const rules = {
      name: (v) => v.trim().length >= 2 || "Please enter your name.",
      email: (v) => /^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(v) || "Please enter a valid email address.",
      address: (v) => v.trim().length >= 5 || "Please enter your street and house number.",
      zip: (v) => /^\d{5}$/.test(v) || "The postal code must have 5 digits.",
    };
    let ok = true;
    for (const [field, rule] of Object.entries(rules)) {
      const result = rule(q(`#${field}`).value);
      q(`[data-testid="error-${field}"]`).textContent = result === true ? "" : result;
      ok = ok && result === true;
    }
    if (!ok) return;
    sessionStorage.setItem("order", JSON.stringify({ number: "LC-" + (10000 + cartCount() * 137), total: cartTotal() }));
    store.cart = {};
    location.href = keep("confirmation.html");
  };
}

function initConfirmation() {
  requireLogin();
  renderHeader();
  const order = JSON.parse(sessionStorage.getItem("order") || "null");
  q('[data-testid="order-number"]').textContent = order ? order.number : "-";
  q('[data-testid="order-total"]').textContent = order ? money(order.total) : "-";
}

document.addEventListener("DOMContentLoaded", () => {
  ({ login: initLogin, shop: initShop, cart: initCart, checkout: initCheckout, confirmation: initConfirmation })[
    document.body.dataset.page]();
});
