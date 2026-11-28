<script>
  import { rupiah } from '#lib/stores/cart.js';
  export let order;

  const dateText = (value) => value
    ? new Intl.DateTimeFormat('id-ID', { dateStyle: 'medium', timeStyle: 'short', timeZone: 'Asia/Jakarta' }).format(new Date(value))
    : '—';
</script>

<section class="receipt" aria-label="Struk transaksi">
  <header>
    <h1>Baso Gerobakan Jono</h1>
    <p>Struk pembayaran</p>
  </header>
  <div class="rule"></div>
  <dl>
    <div><dt>No. transaksi</dt><dd>{order.nomor_transaksi || order.order_id || order.id}</dd></div>
    <div><dt>Waktu</dt><dd>{dateText(order.waktu_transaksi)}</dd></div>
    <div><dt>Pelanggan</dt><dd>{order.nama_pelanggan || 'Pelanggan Umum'}</dd></div>
  </dl>
  <div class="rule"></div>
  <div class="lines">
    {#each order.items || [] as item}
      <article class="line">
        <strong>{item.nama_menu}</strong>
        <span>{item.jumlah} × {rupiah(item.harga_satuan)} <b>{rupiah(item.subtotal)}</b></span>
      </article>
    {/each}
  </div>
  <div class="rule"></div>
  <div class="total"><strong>Total</strong><strong>{rupiah(order.total_harga)}</strong></div>
  <p>Metode pembayaran: {order.metode_bayar}</p>
  {#if order.metode_bayar === 'TUNAI'}
    <div class="total"><span>Uang diterima</span><span>{rupiah(order.uang_diterima)}</span></div>
    <div class="total"><span>Kembalian</span><span>{rupiah(order.kembalian)}</span></div>
  {:else}
    <p class="manual">QRIS dikonfirmasi secara manual oleh kasir.</p>
  {/if}
  <footer>Terima kasih, selamat menikmati!</footer>
</section>

<style>
  .receipt { max-width: 430px; margin: 0 auto; padding: 28px; background: white; border: 1px solid #e6e8e2; border-radius: 14px; color: #24281f; }
  header, footer { text-align: center; } header h1 { margin: 0; font-size: 1.25rem; } header p { margin: 5px 0 16px; color: #6b7166; }
  .rule { border-top: 1px dashed #9da397; margin: 12px 0; }
  dl { margin: 0; } dl div, .total { display: flex; justify-content: space-between; gap: 12px; margin: 5px 0; } dt { color: #6b7166; } dd { margin: 0; text-align: right; }
  .line { display: grid; gap: 4px; padding: 5px 0; } .line span { display: flex; justify-content: space-between; color: #596052; } .line b { color: #24281f; }
  .total { font-size: 1.05rem; } .manual { font-size: .85rem; } footer { margin-top: 22px; color: #596052; }
  @media print {
    :global(body) { background: white !important; }
    .receipt { width: 72mm; max-width: none; margin: 0; padding: 3mm; border: 0; border-radius: 0; font-size: 10pt; }
  }
</style>
