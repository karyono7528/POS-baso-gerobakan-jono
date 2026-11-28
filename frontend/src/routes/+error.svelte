<script>
  import { page } from '$app/state';
  $: status = page.status;
  $: notFound = status === 404;
</script>

<svelte:head><title>{notFound ? 'Halaman tidak ditemukan' : 'Terjadi kesalahan'} · Baso Gerobakan Jono</title></svelte:head>
<main class="error-page">
  <span>{status}</span><p class="eyebrow">{notFound ? 'HALAMAN TIDAK DITEMUKAN' : 'TERJADI KESALAHAN'}</p>
  <h1>{notFound ? 'Sepertinya halaman ini tidak ada.' : (page.error?.message || 'Halaman tidak dapat ditampilkan saat ini.')}</h1>
  <a href="/kasir" class="btn btn-primary">Kembali ke kasir</a>
</main>

<style>
  .error-page { min-height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 24px; }.error-page > span { color: #dce8dd; font: 800 clamp(5rem,15vw,9rem) Manrope; line-height: 1; }.error-page .eyebrow { margin-top: 20px; }.error-page h1 { max-width: 600px; margin: 0 0 24px; }
</style>
