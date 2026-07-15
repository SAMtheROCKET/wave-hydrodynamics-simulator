import assert from "node:assert/strict";
import test from "node:test";

import {
  calculateVisibleParticleDepth,
  calculateWaveBaseDepth,
  calculateWaveProperties,
} from "../docs/physics.mjs";

const baseInput = {
  gravity: 9.81,
  density: 1020.0,
};

test("browser solver matches the historical intermediate-water case", () => {
  const properties = calculateWaveProperties({
    ...baseInput,
    depth: 12.0,
    height: 3.0,
    period: 6.0,
  });
  assert.equal(properties.regime, "INTERMEDIATE WATER");
  assert.ok(Math.abs(properties.wavelength - 50.733493156) < 1.0e-8);
});

test("browser solver matches the analytical deep-water limit", () => {
  const properties = calculateWaveProperties({
    ...baseInput,
    depth: 100.0,
    height: 1.8,
    period: 6.0,
  });
  assert.equal(properties.regime, "DEEP WATER");
  const deepWavelength = baseInput.gravity * 6.0 ** 2 / (2.0 * Math.PI);
  assert.ok(Math.abs(properties.wavelength - deepWavelength) < 1.0e-6);
});

test("browser visualization uses the conventional wave base", () => {
  const input = {
    ...baseInput,
    depth: 100.0,
    height: 1.8,
    period: 6.0,
  };
  const properties = calculateWaveProperties(input);
  const waveBase = calculateWaveBaseDepth(properties.wavelength);
  assert.equal(calculateVisibleParticleDepth(input, properties), waveBase);
});

test("browser solver matches the USACE intermediate-water reference", () => {
  const properties = calculateWaveProperties({
    ...baseInput,
    depth: 2.5,
    height: 1.0,
    period: 10.0,
  });
  assert.equal(properties.regime, "INTERMEDIATE WATER");
  assert.ok(Math.abs(properties.wavelength - 48.7) < 0.02);
});

test("browser solver approaches the shallow-water celerity limit", () => {
  const properties = calculateWaveProperties({
    ...baseInput,
    depth: 1.0,
    height: 0.2,
    period: 20.0,
  });
  const shallowCelerity = Math.sqrt(baseInput.gravity * 1.0);
  assert.equal(properties.regime, "SHALLOW WATER");
  assert.ok(
    Math.abs(properties.phaseCelerity - shallowCelerity)
    / shallowCelerity < 0.003,
  );
});
