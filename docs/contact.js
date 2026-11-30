// The contact page: a click shows the email address as a link.
// The page holds the address in two parts, so a program that collects addresses from web pages does not find it.

document.querySelectorAll("button.email").forEach(function (button) {
  button.addEventListener("click", function () {
    const address = button.dataset.name + "@" + button.dataset.host;
    const link = document.createElement("a");
    link.href = "mailto:" + address;
    link.textContent = address;
    button.replaceWith(link);
  });
});
