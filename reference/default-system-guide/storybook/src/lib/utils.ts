/** Helpers used by the base components of the default guide. */

/** Joins class names; empty, false and undefined parts are left out. */
export function cn(...parts: Array<string | false | null | undefined>): string {
  return parts.filter(Boolean).join(' ');
}

/** A readable form of a role code, for example `role_admin` gives `Role admin`. */
export function roleLabel(code: string): string {
  const text = code.replace(/[_-]+/g, ' ').trim().toLowerCase();
  return text.charAt(0).toUpperCase() + text.slice(1);
}
