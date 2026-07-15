const TWO_PI = 2.0 * Math.PI;
const SHALLOW_LIMIT = 1.0 / 20.0;
const DEEP_LIMIT = 1.0 / 2.0;

export function solveWaveNumber(period, depth, gravity) {
  const omega = TWO_PI / period;
  const target = omega * omega;
  let lower = 1.0e-12;
  let upper = Math.max(target / gravity, omega / Math.sqrt(gravity * depth));
  upper = Math.max(upper, 1.0e-6);
  while (dispersionResidual(upper, depth, gravity, target) < 0.0) {
    upper *= 2.0;
  }
  for (let index = 0; index < 120; index += 1) {
    const middle = 0.5 * (lower + upper);
    const residual = dispersionResidual(middle, depth, gravity, target);
    if (residual > 0.0) {
      upper = middle;
    } else {
      lower = middle;
    }
  }
  return 0.5 * (lower + upper);
}

function dispersionResidual(waveNumber, depth, gravity, target) {
  return gravity * waveNumber * Math.tanh(waveNumber * depth) - target;
}

export function classifyWaterDepth(relativeDepth) {
  if (relativeDepth < SHALLOW_LIMIT) {
    return "SHALLOW WATER";
  }
  if (relativeDepth > DEEP_LIMIT) {
    return "DEEP WATER";
  }
  return "INTERMEDIATE WATER";
}

export function calculateWaveProperties(input) {
  validateInput(input);
  const omega = TWO_PI / input.period;
  const waveNumber = solveWaveNumber(
    input.period,
    input.depth,
    input.gravity,
  );
  const wavelength = TWO_PI / waveNumber;
  const deepWavelength = input.gravity * input.period ** 2 / TWO_PI;
  const relativeDepth = input.depth / wavelength;
  const phaseCelerity = wavelength / input.period;
  const deepCelerity = deepWavelength / input.period;
  const groupFactor = calculateGroupFactor(waveNumber, input.depth);
  const groupCelerity = groupFactor * phaseCelerity;
  const energy = calculateEnergy(input, groupCelerity);
  const shoaling = Math.sqrt(deepCelerity / (2.0 * groupCelerity));
  const deepHeight = input.height / shoaling;
  return {
    omega,
    waveNumber,
    wavelength,
    deepWavelength,
    relativeDepth,
    regime: classifyWaterDepth(relativeDepth),
    phaseCelerity,
    deepCelerity,
    groupFactor,
    groupCelerity,
    ...energy,
    shoaling,
    deepHeight,
    theoryX: input.depth / (input.gravity * input.period ** 2),
    theoryY: input.height / (input.gravity * input.period ** 2),
  };
}

function validateInput(input) {
  const values = [
    input.depth,
    input.height,
    input.period,
    input.gravity,
    input.density,
  ];
  if (values.some((value) => !Number.isFinite(value) || value <= 0.0)) {
    throw new Error("All physical inputs must be finite and greater than zero.");
  }
}

function calculateGroupFactor(waveNumber, depth) {
  const doubledDepth = 2.0 * waveNumber * depth;
  if (doubledDepth > 700.0) {
    return 0.5;
  }
  return 0.5 * (1.0 + doubledDepth / Math.sinh(doubledDepth));
}

function calculateEnergy(input, groupCelerity) {
  const amplitude = input.height / 2.0;
  const component = (
    input.density * input.gravity * amplitude ** 2 / 4.0
  );
  const total = 2.0 * component;
  return {
    potentialEnergy: component,
    kineticEnergy: component,
    totalEnergy: total,
    energyFlux: total * groupCelerity,
  };
}

export function calculateWaveBaseDepth(wavelength) {
  return wavelength / 2.0;
}

export function calculateVisibleParticleDepth(input, properties) {
  return Math.min(input.depth, calculateWaveBaseDepth(properties.wavelength));
}

export function calculateOrbitAxes(referenceZ, input, properties) {
  const amplitude = input.height / 2.0;
  const depthArgument = properties.waveNumber * (input.depth + referenceZ);
  const fullArgument = properties.waveNumber * input.depth;
  return {
    horizontal: amplitude * coshOverSinh(depthArgument, fullArgument),
    vertical: amplitude * sinhOverSinh(depthArgument, fullArgument),
  };
}

export function calculateParticle(referenceX, referenceZ, time, input, props) {
  const phase = props.waveNumber * referenceX - props.omega * time;
  const axes = calculateOrbitAxes(referenceZ, input, props);
  return {
    x: referenceX - axes.horizontal * Math.sin(phase),
    z: referenceZ + axes.vertical * Math.cos(phase),
  };
}

export function calculateMaterialSurface(referenceX, time, input, props) {
  return calculateParticle(referenceX, 0.0, time, input, props);
}

function coshOverSinh(numerator, denominator) {
  if (denominator < 350.0) {
    return Math.cosh(numerator) / Math.sinh(denominator);
  }
  const scale = Math.exp(numerator - denominator);
  const top = 1.0 + Math.exp(-2.0 * numerator);
  const bottom = 1.0 - Math.exp(-2.0 * denominator);
  return scale * top / bottom;
}

function sinhOverSinh(numerator, denominator) {
  if (denominator < 350.0) {
    return Math.sinh(numerator) / Math.sinh(denominator);
  }
  const scale = Math.exp(numerator - denominator);
  const top = 1.0 - Math.exp(-2.0 * numerator);
  const bottom = 1.0 - Math.exp(-2.0 * denominator);
  return scale * top / bottom;
}
