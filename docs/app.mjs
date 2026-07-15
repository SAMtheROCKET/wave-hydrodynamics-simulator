import {
  calculateMaterialSurface,
  calculateOrbitAxes,
  calculateParticle,
  calculateVisibleParticleDepth,
  calculateWaveBaseDepth,
  calculateWaveProperties,
} from "./physics.mjs";

const form = document.querySelector("#wave-form");
const canvas = document.querySelector("#wave-canvas");
const context = canvas.getContext("2d");
const regime = document.querySelector("#regime-banner");
const status = document.querySelector("#status-text");
const resultsBody = document.querySelector("#results-body");
const pauseButton = document.querySelector("#pause-button");
const resumeButton = document.querySelector("#resume-button");
const theoryPoint = document.querySelector("#theory-point");
const theoryMapObject = document.querySelector("#theory-map-object");
const THEORY_X_MIN = 5.0e-4;
const THEORY_X_MAX = 2.0e-1;
const THEORY_Y_MIN = 5.0e-5;
const THEORY_Y_MAX = 5.0e-2;

const SVG_AXES_LEFT = 52.9;
const SVG_AXES_RIGHT = 488.356;
const SVG_AXES_TOP = 29.837813;
const SVG_AXES_BOTTOM = 376.733812;

const SVG_NAMESPACE = "http://www.w3.org/2000/svg";

let activeInput = null;
let activeProperties = null;
let animationStart = null;
let animationRequest = null;
let pausedTime = 0.0;
let running = false;
let pendingTheoryCoordinates = null;

theoryMapObject.addEventListener("load", () => {
  if (pendingTheoryCoordinates === null) {
    return;
  }

  drawTheoryMarker(
    pendingTheoryCoordinates.x,
    pendingTheoryCoordinates.y,
  );
});

form.addEventListener("submit", (event) => {
  event.preventDefault();
  try {
    activeInput = readInput();
    activeProperties = calculateWaveProperties(activeInput);
    populateResults(activeProperties);
    updateTheoryPoint(activeProperties);
    regime.textContent = (
      `${activeProperties.regime}  •  d/L = `
      + activeProperties.relativeDepth.toFixed(5)
    );
    pausedTime = 0.0;
    animationStart = performance.now();
    running = true;
    status.textContent = "Simulation running with the V1.0 Airy solver.";
    requestNextFrame();
  } catch (error) {
    status.textContent = error.message;
  }
});

pauseButton.addEventListener("click", () => {
  if (!running || activeInput === null) {
    return;
  }
  pausedTime = currentPhysicalTime();
  running = false;
  cancelAnimationFrame(animationRequest);
  status.textContent = "Simulation paused.";
});

resumeButton.addEventListener("click", () => {
  if (running || activeInput === null) {
    return;
  }
  animationStart = performance.now() - 1000.0 * pausedTime;
  running = true;
  status.textContent = "Simulation resumed.";
  requestNextFrame();
});

function readInput() {
  return {
    depth: readNumber("depth"),
    height: readNumber("height"),
    period: readNumber("period"),
    gravity: readNumber("gravity"),
    density: readNumber("density"),
  };
}

function readNumber(identifier) {
  return Number(document.querySelector(`#${identifier}`).value);
}

function populateResults(properties) {
  const rows = [
    ["Finite-depth wavelength", properties.wavelength, "m"],
    ["Deep-water wavelength", properties.deepWavelength, "m"],
    ["Phase celerity", properties.phaseCelerity, "m/s"],
    ["Group celerity", properties.groupCelerity, "m/s"],
    ["Group factor", properties.groupFactor, "-"],
    ["Total mean wave energy", properties.totalEnergy, "J/m²"],
    ["Wave energy flux", properties.energyFlux, "W/m"],
    ["Shoaling coefficient", properties.shoaling, "-"],
    ["Equivalent deep-water height", properties.deepHeight, "m"],
  ];
  resultsBody.replaceChildren();
  rows.forEach(([name, value, unit]) => {
    const row = document.createElement("tr");
    row.innerHTML = (
      `<td>${name}</td><td>${Number(value).toPrecision(8)}</td>`
      + `<td>${unit}</td>`
    );
    resultsBody.appendChild(row);
  });
}

function updateTheoryPoint(properties) {
  const horizontalCoordinate = properties.theoryX;
  const verticalCoordinate = properties.theoryY;

  pendingTheoryCoordinates = {
    x: horizontalCoordinate,
    y: verticalCoordinate,
  };

  theoryPoint.textContent = (
    `Current point: d/(gT²) = `
    + `${horizontalCoordinate.toPrecision(6)}, `
    + `H/(gT²) = ${verticalCoordinate.toPrecision(6)}. `
    + "The numerical solver remains Airy / linear theory in V1.0."
  );

  drawTheoryMarker(
    horizontalCoordinate,
    verticalCoordinate,
  );
}

function drawTheoryMarker(
  horizontalCoordinate,
  verticalCoordinate,
) {
  const svgDocument = theoryMapObject.contentDocument;

  if (svgDocument === null) {
    return;
  }

  removeExistingTheoryMarker(svgDocument);

  if (
    !isTheoryPointInsideMap(
      horizontalCoordinate,
      verticalCoordinate,
    )
  ) {
    return;
  }

  const svgPosition = calculateTheoryMarkerPosition(
    horizontalCoordinate,
    verticalCoordinate,
  );

  const markerGroup = createTheoryMarkerGroup(
    svgDocument,
    svgPosition.x,
    svgPosition.y,
  );

  svgDocument.documentElement.appendChild(markerGroup);
}

function removeExistingTheoryMarker(svgDocument) {
  const existingMarker = svgDocument.querySelector(
    "#current-case-marker",
  );

  if (existingMarker !== null) {
    existingMarker.remove();
  }
}

function isTheoryPointInsideMap(
  horizontalCoordinate,
  verticalCoordinate,
) {
  return (
    horizontalCoordinate >= THEORY_X_MIN
    && horizontalCoordinate <= THEORY_X_MAX
    && verticalCoordinate >= THEORY_Y_MIN
    && verticalCoordinate <= THEORY_Y_MAX
  );
}

function calculateTheoryMarkerPosition(
  horizontalCoordinate,
  verticalCoordinate,
) {
  const horizontalFraction = calculateLogFraction(
    horizontalCoordinate,
    THEORY_X_MIN,
    THEORY_X_MAX,
  );

  const verticalFraction = calculateLogFraction(
    verticalCoordinate,
    THEORY_Y_MIN,
    THEORY_Y_MAX,
  );

  return {
    x: (
      SVG_AXES_LEFT
      + horizontalFraction
      * (SVG_AXES_RIGHT - SVG_AXES_LEFT)
    ),
    y: (
      SVG_AXES_BOTTOM
      - verticalFraction
      * (SVG_AXES_BOTTOM - SVG_AXES_TOP)
    ),
  };
}

function calculateLogFraction(
  value,
  minimumValue,
  maximumValue,
) {
  return (
    (Math.log10(value) - Math.log10(minimumValue))
    / (
      Math.log10(maximumValue)
      - Math.log10(minimumValue)
    )
  );
}

function createTheoryMarkerGroup(
  svgDocument,
  horizontalPosition,
  verticalPosition,
) {
  const markerGroup = svgDocument.createElementNS(
    SVG_NAMESPACE,
    "g",
  );

  markerGroup.setAttribute(
    "id",
    "current-case-marker",
  );

  const markerCircle = createTheoryMarkerCircle(
    svgDocument,
    horizontalPosition,
    verticalPosition,
  );

  const markerLabel = createTheoryMarkerLabel(
    svgDocument,
    horizontalPosition,
    verticalPosition,
  );

  markerGroup.appendChild(markerCircle);
  markerGroup.appendChild(markerLabel);

  return markerGroup;
}

function createTheoryMarkerCircle(
  svgDocument,
  horizontalPosition,
  verticalPosition,
) {
  const markerCircle = svgDocument.createElementNS(
    SVG_NAMESPACE,
    "circle",
  );

  markerCircle.setAttribute(
    "cx",
    horizontalPosition.toString(),
  );
  markerCircle.setAttribute(
    "cy",
    verticalPosition.toString(),
  );
  markerCircle.setAttribute("r", "7");
  markerCircle.setAttribute("fill", "#D99A2B");
  markerCircle.setAttribute("stroke", "#111827");
  markerCircle.setAttribute("stroke-width", "2.2");

  return markerCircle;
}

function createTheoryMarkerLabel(
  svgDocument,
  horizontalPosition,
  verticalPosition,
) {
  const markerLabel = svgDocument.createElementNS(
    SVG_NAMESPACE,
    "text",
  );

  const placeLabelLeft = horizontalPosition > 400.0;
  const placeLabelBelow = verticalPosition < 65.0;

  markerLabel.setAttribute(
    "x",
    (
      horizontalPosition
      + (placeLabelLeft ? -12.0 : 12.0)
    ).toString(),
  );

  markerLabel.setAttribute(
    "y",
    (
      verticalPosition
      + (placeLabelBelow ? 23.0 : -13.0)
    ).toString(),
  );

  markerLabel.setAttribute(
    "text-anchor",
    placeLabelLeft ? "end" : "start",
  );

  markerLabel.setAttribute(
    "style",
    [
      "font-size: 10px",
      "font-family: sans-serif",
      "font-weight: 700",
      "fill: #111827",
      "stroke: #ffffff",
      "stroke-width: 3px",
      "paint-order: stroke",
    ].join("; "),
  );

  markerLabel.textContent = "Your case";

  return markerLabel;
}

function requestNextFrame() {
  if (!running) {
    return;
  }
  animationRequest = requestAnimationFrame(drawAnimationFrame);
}

function drawAnimationFrame() {
  resizeCanvas();
  const time = currentPhysicalTime();
  drawWaveField(time);
  requestNextFrame();
}

function currentPhysicalTime() {
  if (activeInput === null || animationStart === null) {
    return 0.0;
  }
  const elapsed = (performance.now() - animationStart) / 1000.0;
  return elapsed % activeInput.period;
}

function resizeCanvas() {
  const ratio = window.devicePixelRatio || 1.0;
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  if (canvas.width === Math.floor(width * ratio)) {
    return;
  }
  canvas.width = Math.floor(width * ratio);
  canvas.height = Math.floor(height * ratio);
  context.setTransform(ratio, 0.0, 0.0, ratio, 0.0, 0.0);
}

function drawWaveField(time) {
  const input = activeInput;
  const properties = activeProperties;
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  context.clearRect(0.0, 0.0, width, height);
  drawBackground(width, height);
  const transform = createTransform(width, height, input, properties);
  drawReferenceLines(transform, input, properties);
  drawOrbits(transform, input, properties);
  drawSurface(transform, time, input, properties);
  drawParticles(transform, time, input, properties);
}

function createTransform(width, height, input, properties) {
  const xMin = -0.03 * properties.wavelength;
  const xMax = 1.03 * properties.wavelength;
  const amplitude = input.height / 2.0;
  const zMin = -input.depth - Math.max(0.05 * input.depth, amplitude);
  const zMax = amplitude + Math.max(0.08 * input.depth, amplitude);
  return {
    x: (value) => 42.0 + (value - xMin) / (xMax - xMin) * (width - 64.0),
    z: (value) => height - 34.0
      - (value - zMin) / (zMax - zMin) * (height - 58.0),
  };
}

function drawBackground(width, height) {
  context.fillStyle = "#f7fafc";
  context.fillRect(0.0, 0.0, width, height);
}

function drawReferenceLines(transform, input, properties) {
  drawHorizontalLine(transform.z(0.0), "#94a3b8", [7, 7]);
  drawHorizontalLine(transform.z(-input.depth), "#6b5e53", []);
  const waveBase = calculateWaveBaseDepth(properties.wavelength);
  if (input.depth > waveBase) {
    drawHorizontalLine(transform.z(-waveBase), "#7c8ba1", [3, 5]);
  }
}

function drawHorizontalLine(yValue, color, dash) {
  context.beginPath();
  context.setLineDash(dash);
  context.strokeStyle = color;
  context.lineWidth = 1.3;
  context.moveTo(0.0, yValue);
  context.lineTo(canvas.clientWidth, yValue);
  context.stroke();
  context.setLineDash([]);
}

function drawOrbits(transform, input, properties) {
  const depth = calculateVisibleParticleDepth(input, properties);
  const columns = [0.25, 0.5, 0.75];
  for (let row = 0; row < 11; row += 1) {
    const referenceZ = -depth * row / 10.0;
    const axes = calculateOrbitAxes(referenceZ, input, properties);
    columns.forEach((fraction) => {
      drawSingleOrbit(
        transform,
        fraction * properties.wavelength,
        referenceZ,
        axes,
      );
    });
  }
}

function drawSingleOrbit(transform, centerX, centerZ, axes) {
  context.beginPath();
  for (let index = 0; index <= 100; index += 1) {
    const angle = 2.0 * Math.PI * index / 100.0;
    const xValue = centerX - axes.horizontal * Math.sin(angle);
    const zValue = centerZ + axes.vertical * Math.cos(angle);
    const pixelX = transform.x(xValue);
    const pixelZ = transform.z(zValue);
    if (index === 0) {
      context.moveTo(pixelX, pixelZ);
    } else {
      context.lineTo(pixelX, pixelZ);
    }
  }
  context.strokeStyle = "rgba(111, 134, 158, 0.55)";
  context.lineWidth = 1.0;
  context.stroke();
}

function drawSurface(transform, time, input, properties) {
  context.beginPath();
  for (let index = 0; index <= 180; index += 1) {
    const referenceX = properties.wavelength * index / 180.0;
    const point = calculateMaterialSurface(
      referenceX,
      time,
      input,
      properties,
    );
    const pixelX = transform.x(point.x);
    const pixelZ = transform.z(point.z);
    if (index === 0) {
      context.moveTo(pixelX, pixelZ);
    } else {
      context.lineTo(pixelX, pixelZ);
    }
  }
  context.strokeStyle = "#1167b1";
  context.lineWidth = 3.0;
  context.stroke();
}

function drawParticles(transform, time, input, properties) {
  const depth = calculateVisibleParticleDepth(input, properties);
  const columns = [0.25, 0.5, 0.75];
  for (let row = 0; row < 11; row += 1) {
    const referenceZ = -depth * row / 10.0;
    columns.forEach((fraction) => {
      const referenceX = fraction * properties.wavelength;
      const point = calculateParticle(
        referenceX,
        referenceZ,
        time,
        input,
        properties,
      );
      context.beginPath();
      context.arc(transform.x(point.x), transform.z(point.z), 3.8, 0, 2 * Math.PI);
      context.fillStyle = "#e6a700";
      context.fill();
      context.strokeStyle = "#7a5600";
      context.lineWidth = 0.8;
      context.stroke();
    });
  }
}
