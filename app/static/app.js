(function () {
  "use strict";
  var sessionId = null;
  var pendingId = null;
  var log = document.getElementById("chat-log");
  var pendingBox = document.getElementById("pending");
  var pendingText = document.getElementById("pending-text");
  var customer = document.getElementById("customer-id");
  var input = document.getElementById("message");

  function addMessage(role, text, sources) {
    var div = document.createElement("div");
    div.className = "msg " + role;
    div.setAttribute("data-testid", "msg-" + role);
    var p = document.createElement("p");
    p.textContent = text;
    div.appendChild(p);
    if (sources && sources.length) {
      var ul = document.createElement("ul");
      ul.setAttribute("data-testid", "sources");
      sources.forEach(function (s) {
        var li = document.createElement("li");
        li.textContent = s;
        ul.appendChild(li);
      });
      div.appendChild(ul);
    }
    log.appendChild(div);
    log.scrollTop = log.scrollHeight;
  }

  function showPending(p) {
    if (!p) {
      pendingId = null;
      pendingBox.hidden = true;
      pendingText.textContent = "";
      return;
    }
    pendingId = p.pending_id;
    pendingText.textContent = "Đơn " + p.order_id + ", sản phẩm " + p.sku + " (" + p.product_name + "), lý do: " + p.reason;
    pendingBox.hidden = false;
  }

  function post(body) {
    if (sessionId) { body.session_id = sessionId; }  // chưa có phiên thì không gửi khoá session_id
    return fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    }).then(function (r) {
      return r.json().then(function (data) {
        if (r.ok) {
          sessionId = data.session_id;
          addMessage("bot", data.reply, data.sources);
          showPending(data.pending_return);
        } else {
          addMessage("error", "Lỗi: " + (data.error || r.status));
          if (r.status === 404) { sessionId = null; }
          if ([404, 409, 503].indexOf(r.status) >= 0) { showPending(null); }
        }
      });
    }).catch(function () {
      addMessage("error", "Không kết nối được máy chủ");
    });
  }

  document.getElementById("chat-form").addEventListener("submit", function (ev) {
    ev.preventDefault();
    var text = input.value.trim();
    if (!text) { return; }
    addMessage("user", text);
    input.value = "";
    post({ customer_id: customer.value.trim(), message: text });
  });

  document.getElementById("confirm-btn").addEventListener("click", function () {
    if (!pendingId) { return; }
    post({ customer_id: customer.value.trim(), confirm_return_id: pendingId });
  });

  customer.addEventListener("change", function () {
    sessionId = null;
    showPending(null);
  });
})();
