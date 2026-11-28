<script>
  import { onMount } from 'svelte';
  import { api } from '#lib/api.js';
  import { rupiah } from '#lib/stores/cart.js';

  const todayJakarta = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Jakarta' }).format(new Date());
  let date = todayJakarta();
  let report = null;
  let loading = false;
  let error = '';

  onMount(() => { fetchReport(); });

  async function fetchReport(event) {
    event?.preventDefault();
    loading = true;
    error = '';
    try { report = await api.dailyReport(date); }
    catch (err) { report = null; error = err.status === 403 ? 'Laporan hanya dapat diakses oleh pemilik.' : err.message || 'Laporan tidak dapat dimuat.'; }
    finally { loading = false; }
  }

  $: paymentRows = report?.per_metode_bayar || report?.per_metode || report?.metode_pembayaran || report?.rincian_metode || [];
  $: soldItems = report?.menu_terjual || report?.items_terjual || report?.rincian_menu || [];
</script>

<svelte:head><title>Laporan Harian · Baso Gerobakan Jono</title></svelte:head>
<div class="page-header"><div><p class="eyebrow">RINGKASAN USAHA</p><h1>Laporan harian</h1><p class="subtitle">Rekap transaksi lunas berdasarkan waktu operasional WIB.</p></div></div>
<form class="filter panel" onsubmit={fetchReport}>
  <div class="field"><label for="date">Tanggal laporan</label><input id="date" type="date" bind:value={date} /></div>
  <button class="btn btn-primary" disabled={loading}>{loading ? 'Memuat…' : 'Tampilkan laporan'}</button>
</form>
{#if error}<div class="alert alert-error" role="alert">{error}</div>{/if}
{#if loading && !report}<p class="empty-state">Memuat laporan…</p>
{:else if report}
  <div class="metrics">
    <article class="metric"><span>Tanggal · zona waktu</span><strong>{report.tanggal || date}</strong><small>{report.zona_waktu || report.timezone || 'Asia/Jakarta'}</small></article>
    <article class="metric"><span>Transaksi lunas</span><strong>{report.jumlah_transaksi_lunas ?? report.jumlah_transaksi ?? report.total_transaksi ?? 0}</strong><small>Tidak termasuk transaksi batal</small></article>
    <article class="metric revenue"><span>Total omzet</span><strong>{rupiah(report.total_omzet ?? report.omzet ?? 0)}</strong><small>Rekap pembayaran sukses</small></article>
  </div>
  <div class="report-grid">
    <section class="panel"><h2>Metode pembayaran</h2>
      {#if paymentRows.length === 0}<p class="empty-state">Belum ada transaksi pada tanggal ini.</p>
      {:else}<div class="table-wrap"><table><thead><tr><th>Metode</th><th>Transaksi</th><th>Omzet</th></tr></thead><tbody>
        {#each paymentRows as row}<tr><td>{row.metode_bayar || row.metode || row.nama}</td><td>{row.jumlah_transaksi ?? row.transaksi ?? row.count ?? 0}</td><td>{rupiah(row.total_omzet ?? row.omzet ?? row.total ?? 0)}</td></tr>{/each}
      </tbody></table></div>{/if}
    </section>
    <section class="panel"><h2>Menu terjual</h2>
      {#if soldItems.length === 0}<p class="empty-state">Belum ada menu terjual.</p>
      {:else}<div class="table-wrap"><table><thead><tr><th>Menu</th><th>Porsi</th><th>Omzet</th></tr></thead><tbody>
        {#each soldItems as row}<tr><td>{row.nama_menu || row.nama}</td><td>{row.jumlah_porsi ?? row.jumlah ?? 0}</td><td>{rupiah(row.total_omzet ?? row.omzet ?? 0)}</td></tr>{/each}
      </tbody></table></div>{/if}
    </section>
  </div>
{/if}

<style>
  .filter { display: flex; align-items: end; gap: 13px; margin-bottom: 20px; padding: 16px 18px; }.filter .field { margin: 0; width: 220px; }.metrics { display: grid; grid-template-columns: repeat(3,1fr); gap: 14px; margin-bottom: 18px; }.metric { display: grid; gap: 8px; padding: 19px; background: white; border: 1px solid var(--border); border-radius: 13px; }.metric span,.metric small { color: var(--muted); font-size: 12px; }.metric strong { font: 800 24px Manrope; }.metric.revenue strong { color: var(--green); }.report-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }.report-grid h2 { margin-top: 0; }
  @media(max-width: 780px) { .metrics,.report-grid { grid-template-columns: 1fr; } .filter { align-items: stretch; flex-direction: column; }.filter .field { width: 100%; } }
</style>
