<script>
  import { goto } from '$app/navigation';
  import { api } from '#lib/api.js';
  import { saveSession } from '#lib/stores/auth.js';

  let username = '';
  let password = '';
  let error = '';
  let loading = false;

  async function submit(event) {
    event.preventDefault();
    error = '';
    loading = true;
    try {
      const result = await api.login({ username: username.trim(), password });
      saveSession(result.access_token, result.user);
      goto(result.user?.peran === 'PEMILIK' ? '/admin/laporan' : '/kasir');
    } catch (err) {
      error = err.message || 'Username atau password tidak sesuai.';
    } finally {
      loading = false;
    }
  }
</script>

<svelte:head><title>Masuk · Baso Gerobakan Jono</title></svelte:head>
<main class="login-page">
  <section class="login-card">
    <a class="brand" href="/login"><span class="brand-mark">BJ</span><span><strong>Baso Jono</strong><small>POS & Operasional</small></span></a>
    <p class="eyebrow">SELAMAT DATANG</p>
    <h1>Masuk ke akun</h1>
    <p class="intro">Kelola transaksi dan operasional harian dengan mudah.</p>
    {#if error}<div class="alert alert-error" role="alert">{error}</div>{/if}
    <form onsubmit={submit}>
      <div class="field"><label for="username">Username</label><input id="username" autocomplete="username" bind:value={username} required /></div>
      <div class="field"><label for="password">Password</label><input id="password" type="password" autocomplete="current-password" bind:value={password} required /></div>
      <button class="btn btn-primary submit" type="submit" disabled={loading}>{loading ? 'Memeriksa…' : 'Masuk'}</button>
    </form>
    <p class="hint">Akses diberikan oleh pemilik usaha.</p>
  </section>
</main>

<style>
  .login-page { min-height: 100vh; display: grid; place-items: center; padding: 22px; background: radial-gradient(circle at 20% 5%, #e8efe7, transparent 38%), #f5f6f2; }
  .login-card { width: min(100%, 430px); padding: 38px; border: 1px solid #e6e9e2; border-radius: 18px; background: white; box-shadow: 0 20px 70px #25332412; }
  .brand { display: flex; align-items: center; gap: 11px; margin-bottom: 38px; }.brand strong,.brand small { display: block; }.brand strong { font: 800 15px Manrope; }.brand small { margin-top: 3px; color: #757b70; font-size: 12px; }
  .eyebrow { margin-bottom: 8px; }.intro { color: #757b70; font-size: 14px; margin: 8px 0 24px; }.submit { width: 100%; margin-top: 2px; }.hint { text-align: center; color: #878d82; font-size: 12px; margin: 18px 0 0; }
  @media(max-width: 480px) { .login-card { padding: 28px 22px; } }
</style>
