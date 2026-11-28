<script>
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { api, records } from '#lib/api.js';
  import { cart, cartTotal, addToCart, changeQuantity, removeFromCart, getChange, rupiah } from '#lib/stores/cart.js';

  let menus = [];
  let search = '';
  let customer = '';
  let method = 'TUNAI';
  let cashReceived = '';
  let qrisConfirmed = false;
  let error = '';
  let loading = true;
  let submitting = false;

  $: filtered = menus.filter((menu) => menu.aktif && `${menu.nama} ${menu.kategori}`.toLowerCase().includes(search.toLowerCase()));
  $: cashChange = getChange($cartTotal, cashReceived);
  $: cashValid = method !== 'TUNAI' || cashChange !== null;
  $: canSubmit = $cart.length > 0 && cashValid && (method !== 'QRIS' || qrisConfirmed) && !submitting;

  onMount(() => { loadMenus(); });

  async function loadMenus() {
    loading = true;
    try {
      menus = records(await api.menus()).filter((menu) => menu.aktif);
    } catch (err) {
      error = err.message || 'Menu belum dapat dimuat.';
    } finally {
      loading = false;
    }
  }

  function add(menu) {
    const item = $cart.find((entry) => entry.id === menu.id);
    if ((item?.jumlah || 0) >= menu.stok) return;
    addToCart(menu);
  }

  async function checkout(event) {
    event.preventDefault();
    if (!canSubmit) return;
    if (!window.confirm(`Konfirmasi transaksi ${rupiah($cartTotal)}?`)) return;
    error = '';
    submitting = true;
    const idempotencyKey = globalThis.crypto?.randomUUID?.() || `order-${Date.now()}-${Math.random().toString(36).slice(2)}`;
    const payload = {
      nama_pelanggan: customer.trim() || 'Pelanggan Umum',
      metode_bayar: method,
      items: $cart.map((item) => ({ menu_id: item.id, jumlah: item.jumlah })),
      ...(method === 'TUNAI' ? { uang_diterima: Number(cashReceived) } : { konfirmasi_qris_manual: true })
    };
    try {
      const order = await api.createOrder(payload, idempotencyKey);
      cart.set([]);
      await loadMenus();
      goto(`/orders/${order.order_id || order.id}`);
    } catch (err) {
      error = err.status === 409
        ? 'Stok berubah atau tidak mencukupi. Keranjang tetap tersimpan; sesuaikan jumlah setelah memeriksa stok terbaru.'
        : err.message || 'Transaksi gagal diproses.';
      if (err.status === 409) {
        try { menus = records(await api.menus()).filter((menu) => menu.aktif); } catch { /* keep last known stock */ }
      }
    } finally {
      submitting = false;
    }
  }
</script>

<svelte:head><title>Kasir · Baso Gerobakan Jono</title></svelte:head>
<div class="page-header">
  <div><p class="eyebrow">POINT OF SALE</p><h1>Kasir</h1><p class="subtitle">Pilih menu, atur pesanan, lalu selesaikan pembayaran.</p></div>
  <div class="today">{new Intl.DateTimeFormat('id-ID', { dateStyle: 'full', timeZone: 'Asia/Jakarta' }).format(new Date())}</div>
</div>
{#if error}<div class="alert alert-error" role="alert">{error}</div>{/if}
<div class="pos-layout">
  <section class="menu-area">
    <div class="menu-toolbar"><h2>Daftar menu</h2><input aria-label="Cari menu" placeholder="Cari menu…" bind:value={search} /></div>
    {#if loading}<p class="empty-state">Memuat daftar menu…</p>
    {:else if filtered.length === 0}<p class="empty-state">Menu tidak ditemukan.</p>
    {:else}
      <div class="menu-grid">
        {#each filtered as menu (menu.id)}
          {@const inCart = $cart.find((item) => item.id === menu.id)?.jumlah || 0}
          <button class="menu-card" onclick={() => add(menu)} disabled={menu.stok < 1 || inCart >= menu.stok} aria-label={`Tambah ${menu.nama}`}>
            <span class="category">{menu.kategori}</span><strong>{menu.nama}</strong><b>{rupiah(menu.harga)}</b>
            <span class:badge-out={menu.stok === 0} class="badge">{menu.stok === 0 ? 'Habis' : `Stok ${menu.stok}`}</span>
          </button>
        {/each}
      </div>
    {/if}
  </section>
  <form class="cart-panel panel" onsubmit={checkout}>
    <div class="cart-heading"><h2>Pesanan</h2><span class="badge">{$cart.reduce((sum, item) => sum + item.jumlah, 0)} item</span></div>
    <div class="field"><label for="customer">Nama pelanggan <span class="muted">(opsional)</span></label><input id="customer" placeholder="Pelanggan Umum" bind:value={customer} /></div>
    {#if $cart.length === 0}<div class="empty-state cart-empty">Keranjang masih kosong.<br />Pilih menu untuk mulai.</div>
    {:else}
      <div class="cart-items">
        {#each $cart as item (item.id)}
          <article class="cart-item">
            <div class="item-info"><strong>{item.nama}</strong><small>{rupiah(item.harga)} / item</small></div>
            <div class="quantity"><button type="button" aria-label="Kurangi jumlah" onclick={() => changeQuantity(item.id, -1)}>−</button><span>{item.jumlah}</span><button type="button" aria-label="Tambah jumlah" disabled={item.jumlah >= item.stok} onclick={() => changeQuantity(item.id, 1)}>+</button></div>
            <strong class="item-total">{rupiah(item.harga * item.jumlah)}</strong>
            <button type="button" class="remove" aria-label={`Hapus ${item.nama}`} onclick={() => removeFromCart(item.id)}>×</button>
          </article>
        {/each}
      </div>
    {/if}
    <div class="total-row"><span>Total pembayaran</span><strong>{rupiah($cartTotal)}</strong></div>
    <fieldset class="payment-method"><legend>Metode pembayaran</legend>
      <label><input type="radio" name="method" value="TUNAI" bind:group={method} /> Tunai</label>
      <label><input type="radio" name="method" value="QRIS" bind:group={method} /> QRIS</label>
    </fieldset>
    {#if method === 'TUNAI'}
      <div class="field"><label for="cash">Uang diterima (Rp)</label><input id="cash" type="number" min={$cartTotal} step="1" inputmode="numeric" bind:value={cashReceived} required /></div>
      <div class="change-preview"><span>Kembalian</span><strong>{cashChange === null ? '—' : rupiah(cashChange)}</strong></div>
      {#if $cart.length && !cashValid}<p class="validation">Uang diterima harus minimal sebesar total.</p>{/if}
    {:else}
      <div class="alert alert-info qris-note">Pembayaran QRIS diverifikasi secara manual. Pastikan pembayaran pelanggan telah diterima sebelum melanjutkan.</div>
      <label class="confirm"><input type="checkbox" bind:checked={qrisConfirmed} /> Saya telah memeriksa pembayaran QRIS pelanggan.</label>
    {/if}
    <button class="btn btn-primary pay-button" type="submit" disabled={!canSubmit}>{submitting ? 'Memproses…' : `Konfirmasi · ${rupiah($cartTotal)}`}</button>
  </form>
</div>

<style>
  .today { color: #777e72; font-size: 12px; }.pos-layout { display: grid; grid-template-columns: minmax(0, 1fr) minmax(330px, 390px); gap: 22px; align-items: start; }.menu-area { min-width: 0; }
  .menu-toolbar { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin: 2px 0 16px; }.menu-toolbar h2,.cart-heading h2 { margin: 0; }.menu-toolbar input { width: min(260px, 55%); border: 1px solid var(--border); border-radius: 8px; min-height: 40px; padding: 0 12px; }
  .menu-grid { display: grid; grid-template-columns: repeat(auto-fill,minmax(170px,1fr)); gap: 12px; }.menu-card { text-align: left; min-height: 166px; display: flex; flex-direction: column; align-items: start; gap: 11px; padding: 15px; border: 1px solid var(--border); border-radius: 12px; background: white; color: #262a22; }.menu-card:not(:disabled):hover { border-color: #9db8a2; box-shadow: 0 5px 18px #345d3c12; }.menu-card:disabled { opacity: .6; cursor: not-allowed; }.menu-card strong { font: 700 14px Manrope; }.menu-card b { margin-top: auto; color: var(--green); }.category { font-size: 10px; text-transform: uppercase; color: #8a9085; letter-spacing: .08em; }
  .cart-panel { position: sticky; top: 20px; padding: 19px; }.cart-heading { display: flex; align-items: center; justify-content: space-between; margin-bottom: 18px; }.cart-empty { padding: 18px; font-size: 13px; }.cart-items { max-height: 285px; overflow: auto; }.cart-item { display: grid; grid-template-columns: minmax(0,1fr) auto; gap: 8px; padding: 12px 0; border-top: 1px solid var(--border); }.item-info { display: grid; gap: 4px; }.item-info strong { font-size: 13px; }.item-info small { color: var(--muted); font-size: 11px; }.quantity { display: flex; align-items: center; gap: 9px; }.quantity button { border: 1px solid var(--border); background: white; width: 25px; height: 25px; border-radius: 7px; }.quantity button:disabled { opacity: .4; }.item-total { text-align: right; font-size: 12px; }.remove { border: 0; background: transparent; color: #a0a59a; font-size: 17px; }
  .total-row { display: flex; justify-content: space-between; padding: 16px 0; margin-top: 8px; border-top: 1px solid var(--border); }.total-row strong { color: var(--green); font-size: 18px; }.payment-method { border: 0; padding: 0; display: flex; gap: 18px; margin: 0 0 16px; }.payment-method legend { font-weight: 700; font-size: 12px; margin-bottom: 10px; }.payment-method label,.confirm { display: flex; gap: 7px; align-items: center; font-size: 13px; }.change-preview { background: #f3f6f1; padding: 11px 12px; display: flex; justify-content: space-between; border-radius: 8px; font-size: 13px; }.validation { color: var(--red); font-size: 12px; }.qris-note { font-size: 12px; margin-bottom: 10px; }.confirm { align-items: flex-start; line-height: 1.4; margin: 12px 0 18px; }.pay-button { width: 100%; }.pay-button:disabled { opacity: .5; cursor: not-allowed; }
  @media(max-width: 1050px) { .pos-layout { grid-template-columns: 1fr; }.cart-panel { position: static; } }
</style>
