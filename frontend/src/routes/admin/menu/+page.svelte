<script>
  import { onMount } from 'svelte';
  import { api, records } from '#lib/api.js';
  import { rupiah } from '#lib/stores/cart.js';

  let menus = [];
  let loading = true;
  let saving = false;
  let error = '';
  let notice = '';
  let editing = null;
  let form = { nama: '', kategori: 'Makanan', harga: 0 };

  onMount(() => { load(); });

  async function load() {
    loading = true;
    try { menus = records(await api.menus()); }
    catch (err) { error = err.message || 'Daftar menu tidak dapat dimuat.'; }
    finally { loading = false; }
  }

  function edit(menu) {
    editing = menu.id;
    form = { nama: menu.nama, kategori: menu.kategori, harga: menu.harga };
    error = '';
    notice = '';
  }

  function newMenu() {
    editing = 'new';
    form = { nama: '', kategori: 'Makanan', harga: 0 };
    error = '';
    notice = '';
  }

  async function save(event) {
    event.preventDefault();
    saving = true;
    error = '';
    try {
      const payload = { nama: form.nama.trim(), kategori: form.kategori, harga: Number(form.harga) };
      if (editing === 'new') await api.createMenu(payload);
      else await api.updateMenu(editing, payload);
      editing = null;
      notice = 'Perubahan menu berhasil disimpan.';
      await load();
    } catch (err) { error = err.message || 'Perubahan menu gagal disimpan.'; }
    finally { saving = false; }
  }

  async function toggleActive(menu) {
    error = '';
    notice = '';
    try {
      await api.updateMenu(menu.id, { aktif: !menu.aktif });
      notice = menu.aktif ? 'Menu dinonaktifkan.' : 'Menu diaktifkan.';
      await load();
    } catch (err) { error = err.message || 'Status menu gagal diperbarui.'; }
  }
</script>

<svelte:head><title>Manajemen Menu · Baso Gerobakan Jono</title></svelte:head>
<div class="page-header">
  <div><p class="eyebrow">PENGELOLAAN KATALOG</p><h1>Menu</h1><p class="subtitle">Atur nama, kategori, harga, dan ketersediaan menu.</p></div>
  <button class="btn btn-primary no-print" onclick={newMenu}>＋ Tambah menu</button>
</div>
{#if error}<div class="alert alert-error" role="alert">{error}</div>{/if}
{#if notice}<div class="alert alert-info" role="status">{notice}</div>{/if}
{#if editing !== null}
  <form class="panel editor" onsubmit={save}>
    <div class="editor-heading"><h2>{editing === 'new' ? 'Tambah menu' : 'Ubah menu'}</h2><button class="close" type="button" aria-label="Tutup form" onclick={() => editing = null}>×</button></div>
    <div class="form-grid">
      <div class="field"><label for="nama">Nama menu</label><input id="nama" maxlength="100" bind:value={form.nama} required /></div>
      <div class="field"><label for="kategori">Kategori</label><select id="kategori" bind:value={form.kategori}><option>Makanan</option><option>Minuman</option></select></div>
      <div class="field"><label for="harga">Harga (Rp)</label><input id="harga" type="number" min="0" step="1" bind:value={form.harga} required /></div>
    </div>
    <div class="actions"><button type="button" class="btn btn-secondary" onclick={() => editing = null}>Batal</button><button class="btn btn-primary" disabled={saving}>{saving ? 'Menyimpan…' : 'Simpan menu'}</button></div>
  </form>
{/if}
<section class="panel">
  {#if loading}<p class="empty-state">Memuat menu…</p>
  {:else if menus.length === 0}<p class="empty-state">Belum ada menu. Tambahkan menu pertama.</p>
  {:else}
    <div class="table-wrap"><table>
      <thead><tr><th>Nama menu</th><th>Kategori</th><th>Harga</th><th>Stok</th><th>Status</th><th>Aksi</th></tr></thead>
      <tbody>{#each menus as menu (menu.id)}
        <tr><td><strong>{menu.nama}</strong></td><td>{menu.kategori}</td><td>{rupiah(menu.harga)}</td><td>{menu.stok}</td><td><span class:badge-out={!menu.aktif} class="badge">{menu.aktif ? 'Aktif' : 'Nonaktif'}</span></td>
          <td><div class="actions"><button class="text-button" onclick={() => edit(menu)}>Ubah</button><button class="text-button" onclick={() => toggleActive(menu)}>{menu.aktif ? 'Nonaktifkan' : 'Aktifkan'}</button></div></td></tr>
      {/each}</tbody>
    </table></div>
  {/if}
</section>

<style>
  .editor { margin-bottom: 18px; }.editor-heading { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }.editor-heading h2 { margin: 0; }.close { border: 0; background: transparent; font-size: 24px; color: var(--muted); }.form-grid { display: grid; grid-template-columns: 2fr 1fr 1fr; gap: 14px; }.actions { display: flex; justify-content: flex-end; gap: 8px; align-items: center; }.text-button { border: 0; background: transparent; color: var(--green); font-weight: 700; font-size: 12px; }.table-wrap td:last-child,.table-wrap th:last-child { min-width: 180px; }.table-wrap td .actions { justify-content: flex-end; }
  @media(max-width: 700px) { .form-grid { grid-template-columns: 1fr; gap: 0; } }
</style>
