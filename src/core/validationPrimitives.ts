/**
 * The validators' shared primitives (pass TD, docs/TECH_DEBT_PLAN.md W1): a leaf module, so that schemaValidation.ts
 * can import its sub-validators without their importing it back. schemaValidation.ts re-exports `ValidationError`.
 */
export class ValidationError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'ValidationError';
  }
}

export function formatError(path: string, expected: string, got: unknown): string {
  const gotType = got === null ? 'null' : Array.isArray(got) ? 'array' : typeof got;
  return `${path}: expected ${expected}, got ${gotType}`;
}

export function assertType(path: string, value: unknown, expected: string): void {
  const actual = value === null ? 'null' : Array.isArray(value) ? 'array' : typeof value;
  if (actual !== expected) {
    throw new ValidationError(formatError(path, expected, value));
  }
}

export function assertString(path: string, value: unknown): asserts value is string {
  assertType(path, value, 'string');
}

export function assertNumber(path: string, value: unknown): asserts value is number {
  assertType(path, value, 'number');
}

export function assertArray(path: string, value: unknown): asserts value is unknown[] {
  if (!Array.isArray(value)) {
    throw new ValidationError(formatError(path, 'array', value));
  }
}

export function assertObject(path: string, value: unknown): asserts value is Record<string, unknown> {
  if (value === null || typeof value !== 'object' || Array.isArray(value)) {
    throw new ValidationError(formatError(path, 'object', value));
  }
}

/** `v` as a plain object, or a ValidationError `path: expected object`. */
export function object(path: string, v: unknown): Record<string, unknown> {
  if (typeof v !== 'object' || v === null || Array.isArray(v)) throw new ValidationError(`${path}: expected object`);
  return v as Record<string, unknown>;
}

export const isInt = (v: unknown): v is number => typeof v === 'number' && Number.isInteger(v);
