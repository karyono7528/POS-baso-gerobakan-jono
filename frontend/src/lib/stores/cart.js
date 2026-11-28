import { writable, derived } from 'svelte/store';

export const cart = writable([]);
export const cartTotal = derived(cart, ($cart) =>
  $cart.reduce((sum, item) => sum + item.harga * item.jumlah, 0)
);

export function addToCart(menu) {
  cart.update((items) => {
    const existing = items.find((item) => item.id === menu.id);
    const count = (existing?.jumlah || 0) + 1;
    if (count > menu.stok) return items;
    return existing
      ? items.map((item) => item.id === menu.id ? { ...item, jumlah: count } : item)
      : [...items, { ...menu, jumlah: 1 }];
  });
}

export function changeQuantity(menuId, delta) {
  cart.update((items) => items
    .map((item) => item.id === menuId
      ? { ...item, jumlah: Math.min(item.stok, item.jumlah + delta) }
      : item)
    .filter((item) => item.jumlah > 0));
}

export function removeFromCart(menuId) {
  cart.update((items) => items.filter((item) => item.id !== menuId));
}

export function reconcileStock(menus) {
  const stockById = new Map(menus.map((menu) => [menu.id, menu.stok]));
  cart.update((items) => items.map((item) => ({
    ...item,
    stok: stockById.has(item.id) ? stockById.get(item.id) : item.stok,
    jumlah: Math.min(item.jumlah, stockById.has(item.id) ? stockById.get(item.id) : item.jumlah)
  })).filter((item) => item.jumlah > 0));
}

export function rupiah(value = 0) {
  return new Intl.NumberFormat('id-ID', {
    style: 'currency',
    currency: 'IDR',
    maximumFractionDigits: 0
  }).format(Number(value) || 0);
}

export function getChange(total, received) {
  const amount = Number(received);
  return Number.isInteger(amount) && amount >= total ? amount - total : null;
}
