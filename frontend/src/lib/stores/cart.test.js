import { describe, expect, it } from 'vitest';
import { addToCart, cart, changeQuantity, getChange } from './cart.js';

describe('cash change preview', () => {
  it('calculates change only when the received amount covers the total', () => {
    expect(getChange(24000, 50000)).toBe(26000);
    expect(getChange(24000, 20000)).toBeNull();
    expect(getChange(24000, 'bad')).toBeNull();
  });
});

describe('cart stock limits', () => {
  it('does not add or increase a line above its last known stock', () => {
    const menu = { id: 8, nama: 'Baso', harga: 12000, stok: 1 };
    addToCart(menu);
    addToCart(menu);
    changeQuantity(menu.id, 1);
    let items;
    const unsubscribe = cart.subscribe((value) => { items = value; });
    expect(items).toHaveLength(1);
    expect(items[0].jumlah).toBe(1);
    unsubscribe();
    cart.set([]);
  });
});
