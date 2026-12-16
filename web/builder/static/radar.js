(function () {
  const svg = document.querySelector(".bb-radar");
  if (!svg) return;
  const center = Number(svg.dataset.center);
  const axes = svg.querySelectorAll(".bb-radar-axis");
  const shape = svg.querySelector(".bb-radar-shape");
  const sliders = document.querySelectorAll('.bb-form input[type="range"]');

  function scale(end, value) {
    return (center + (Number(end) - center) * value).toFixed(1);
  }

  function redraw() {
    const points = Array.from(sliders, (slider, i) => {
      const value = Number(slider.value);
      const x = scale(axes[i].getAttribute("x2"), value);
      const y = scale(axes[i].getAttribute("y2"), value);
      return `${x},${y}`;
    });
    shape.setAttribute("points", points.join(" "));
  }

  sliders.forEach((slider) => slider.addEventListener("input", redraw));
})();
