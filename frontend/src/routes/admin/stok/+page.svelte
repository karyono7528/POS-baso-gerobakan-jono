<script>
  import { onMount } from 'svelte';
  import { api, records } from '#lib/api.js';

  let menus = [];
  let desired = {};
  let notes = {};
  let loading = true;
  let error = '';
  let notice = '';
  let savingId = null;

  onMount(() => { load(); });

  async function load() {
    loading = true;
    try {
      menus = records(await api.menus());
      desired = Object.fromEntries(menus.map((menu) => [menu.id, menu.stok]));
    } catch (err) { error = err.message || 'Data stok tidak dapat dimuat.'; }
    finally { loading = false; }
  }

  async function saveStock(menu) {
    const stock = Number(desired[menu.id]);
    if (!Number.isInteger(stock) || stock < 0) {
      error = 'Stok harus berupa bilangan bulat nol atau lebih.';
      return;
    }
    savingId = menu.id;
    error = '';
    notice = '';
    try {
      await api.setStock(menu.id, { stok: stock, catatan: notes[menu.id]?.trim() || null });
      notice = `Stok ${menu.nama} ditetapkan menjadi ${stock}.`;
      await load();
    } catch (err) { error = err.message || 'Perubahan stok gagal disimpan.'; }
    finally { savingId = null; }
  }
</script>

<svelte:head><title>Stok · Baso Gerobakan Jono</title></svelte:head>
<div class="page-header"><div><p class="eyebrow">PERSEDIAAN</p><h1>Pengaturan stok</h1><p class="subtitle">Tetapkan stok tersedia untuk persiapan operasional. Riwayat perubahan disimpan.</p></div></div>
<div class="alert alert-info">Nilai yang dimasukkan adalah stok akhir yang diinginkan (Set stok menjadi N), bukan jumlah tambahan.</div>
{#if error}<div class="alert alert-error" role="alert">{error}</div>{/if}
{#if notice}<div class="alert alert-info" role="status">{notice}</div>{/if}
<section class="panel">
  {#if loading}<p class="empty-state">Memuat data stok…</p>
  {:else if menus.length === 0}<p class="empty-state">Belum ada menu untuk diatur stoknya.</p>
  {:else}
    <div class="table-wrap"><table>
      <thead><tr><th>Menu</th><th>Stok saat ini</th><th>Stok tersedia baru</th><th>Catatan (opsional)</th><th></th></tr></thead>
      <tbody>{#each menus as menu (menu.id)}
        <tr><td><strong>{menu.nama}</strong><small class="category">{menu.kategori}</small></td><td>{menu.stok}</td>
          <td><input class="stock-input" type="number" min="0" step="1" aria-label={`Stok baru ${menu.nama}`} bind:value={desired[menu.id]} /></td>
          <td><input class="note-input" aria-label={`Catatan ${menu.nama}`} placeholder="Contoh: stok persiapan pagi" bind:value={notes[menu.id]} /></td>
          <td><button class="btn btn-primary save" disabled={savingId === menu.id || Number(desired[menu.id]) === menu.stok} onclick={() => saveStock(menu)}>{savingId === menu.id ? 'Menyimpan…' : 'Simpan'}</button></td></tr>
      {/each}</tbody>
    </table></div>
  {/if}
</section>

<style>
  .category { display: block; color: var(--muted); margin-top: 4px; font-size: 11px; }.stock-input,.note-input { width: 100%; min-height: 38px; border: 1px solid var(--border); border-radius: 7px; padding: 0 9px; }.stock-input { max-width: 115px; }.note-input { min-width: 150px; }.save { min-height: 36px; padding: 0 11px; font-size: 12px; }
</style>
