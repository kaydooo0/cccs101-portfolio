/* Contact form: sends the message through FormSubmit (https://formsubmit.co) to Schyd's Gmail.
   Without JavaScript the form still works: the browser posts it straight to FormSubmit (see the form's action).
   With JavaScript the message is sent in the background, so the visitor stays on this page and sees a short status message. */
(function () {
  var form = document.getElementById("contact-form");
  var status = document.getElementById("form-status");
  if (!form || !status || !window.fetch) { return; }

  var EMAIL = "schydashley1014@gmail.com";
  var ENDPOINT = "https://formsubmit.co/ajax/" + EMAIL;
  var button = form.querySelector('button[type="submit"]');

  function show(state, text) {
    status.setAttribute("data-state", state);
    status.textContent = text;
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    if (!form.checkValidity()) { form.reportValidity(); return; }

    var data = {};
    new FormData(form).forEach(function (value, key) { data[key] = value; });

    button.disabled = true;
    show("sending", "Sending your message...");

    fetch(ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json", "Accept": "application/json" },
      body: JSON.stringify(data)
    })
      .then(function (response) {
        return response.json().then(function (body) { return { ok: response.ok, body: body }; });
      })
      .then(function (result) {
        if (result.ok && String(result.body.success) === "true") {
          form.reset();
          show("success", "Thank you! Your message was sent. I will reply to the email you gave.");
        } else {
          throw new Error("FormSubmit did not accept the message");
        }
      })
      .catch(function () {
        show("error", "Sorry, the message could not be sent. Please try again in a moment, or email me at " + EMAIL + ".");
      })
      .then(function () { button.disabled = false; });
  });
})();
