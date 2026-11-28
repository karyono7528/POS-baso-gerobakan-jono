<script>
  import { user } from '#lib/stores/auth.js';
</script>

<svelte:head><title>Akses ditolak · Baso Gerobakan Jono</title></svelte:head>
<main class="denied">
  <span>403</span><p class="eyebrow">AKSES DITOLAK</p><h1>Halaman ini tidak tersedia untuk akun Anda.</h1>
  <p class="muted">{$user?.peran === 'KASIR' ? 'Laporan dan pengaturan hanya dapat diakses oleh pemilik.' : 'Anda tidak memiliki izin untuk membuka halaman ini.'}</p>
  <a class="btn btn-primary" href={$user ? '/kasir' : '/login'}>{$user ? 'Kembali ke kasir' : 'Kembali ke login'}</a>
</main>

<style>
  .denied { min-height: 100vh; display: flex; align-items: center; justify-content: center; flex-direction: column; text-align: center; padding: 24px; }.denied > span { color: #dce8dd; font: 800 clamp(5rem,15vw,9rem) Manrope; line-height: 1; }.denied .eyebrow { margin-top: 20px; }.denied h1 { max-width: 500px; }.denied .muted { margin: 0 0 24px; }
</style>
