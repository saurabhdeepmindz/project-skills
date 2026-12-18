/**
 * @file    ux-spec.example.ts
 * @module  Tests (UX fidelity)
 *
 * @description
 * Example of a UX spec: one screen with its normal state and an error state. Copy to `<frontend>/tests/ux/<module>.ux.spec.ts` and change the names, files and addresses.
 *
 * @author  Deepmindz AMS team
 * @version 1.0.0
 * @since   2026-11-26
 */
import { expect, test } from '@playwright/test';
import { compareScreen, type UxScreen } from './ux-compare';

const BASE = 'http://localhost:3001';
const json = (body: unknown, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });

const SCREENS: UxScreen[] = [
  { id: 'UX-<MOD>-01-main', hf: { file: '<IA folder>/HF-<ID>-<name>.html' }, app: { url: '/<route>', prepare: async (page) => { await page.route('**/api/**', (r) => r.fulfill(json({ data: {} }))); } } },
  {
    id: 'UX-<MOD>-01-error',
    hf: { file: '<IA folder>/HF-<ID>-<name>.html', suffix: '#error' },
    app: { url: '/<route>', steps: async (page) => { await page.getByRole('button', { name: 'Save' }).click(); } },
    mask: [], // list a selector only for text that cannot be fixed (a clock); say why
  },
];

test.describe('UX fidelity: <module> screens against the high-fidelity design', () => {
  for (const s of SCREENS) {
    test(s.id, async ({ browser }) => {
      const r = await compareScreen(browser, BASE, s);
      console.warn(`${r.id}: ${r.passed ? 'PASS' : 'FAIL'} ${r.diffPixels} px (${(r.ratio * 100).toFixed(2)} %)`);
      expect(r.sameSize, `page size HF ${r.hfSize} vs app ${r.appSize}`).toBe(true);
      expect(r.ratio, `${r.diffPixels} of ${r.totalPixels} pixels differ`).toBeLessThanOrEqual(s.maxDiffRatio ?? 0.005);
    });
  }
});
