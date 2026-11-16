/* <head> da sinxron yuklanadi: animatsiya klasslari birinchi chizishdan oldin qoʻyiladi (miltillash boʻlmasin). */
(function (d) {
  var c = d.documentElement.classList;
  c.remove('no-js');
  c.add('js');
  try {
    c.add(window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'motion-off' : 'motion-on');
  } catch (e) { c.add('motion-off'); }
})(document);
