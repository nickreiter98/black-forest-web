/* Cuckoo clock: shows real time, bird pops out when Contact is in view,
   and on each full hour. No tracking, no external requests. */
(function () {
  var cuckoo = document.getElementById("cuckoo");
  var hh = document.getElementById("hh");
  var mh = document.getElementById("mh");
  if (!cuckoo || !hh || !mh) return;

  function setHands() {
    var now = new Date();
    var h = now.getHours() % 12;
    var m = now.getMinutes();
    hh.setAttribute("transform", "rotate(" + (h * 30 + m * 0.5) + " 52 78)");
    mh.setAttribute("transform", "rotate(" + (m * 6) + " 52 78)");
    return m;
  }

  setHands();
  setInterval(function () {
    var m = setHands();
    if (m === 0) popBird(4000);
  }, 30000);

  var popTimer = null;
  function popBird(ms) {
    cuckoo.classList.add("pop");
    clearTimeout(popTimer);
    popTimer = setTimeout(function () {
      if (!contactVisible) cuckoo.classList.remove("pop");
    }, ms || 4000);
  }

  var contactVisible = false;
  var contact = document.getElementById("contact");
  if (contact && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        contactVisible = e.isIntersecting;
        if (contactVisible) cuckoo.classList.add("pop");
        else cuckoo.classList.remove("pop");
      });
    }, { threshold: 0.35 });
    io.observe(contact);
  }
})();
