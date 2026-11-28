<script>
  import { onMount } from 'svelte';
  import { page } from '$app/state';
  import { goto } from '$app/navigation';
  import { api } from '#lib/api.js';
  import Receipt from '#lib/components/Receipt.svelte';

  let order = null;
  let loading = true;
  let error = '';

  onMount(async () => {
    try { order = await api.order(page.params.id); }
    catch (err) {
      if (err.status === 401) goto('/login');
      else error = err.status === 403 ? 'Anda tidak memiliki akses ke transaksi ini.' : err.message || 'Struk tidak dapat dimuat.';
    } finally { loading = false; }
  });
</script>

<svelte:head><title>Struk transaksi · Baso Gerobakan Jono</title></svelte:head>
<main class="order-page">
  <div class="actions no-print"><a href="/kasir" class="btn btn-secondary">← Kembali ke kasir</a>{#if order}<button class="btn btn-primary" onclick={() => window.print()}>Cetak struk</button>{/if}</div>
  {#if loading}<p class="empty-state">Memuat struk…</p>
  {:else if error}<div class="alert alert-error">{error}</div>
  {:else if order}<Receipt {order} />{/if}
</main>

<style>
  .order-page { max-width: 850px; margin: 0 auto; padding: 28px 18px; }.actions { display: flex; justify-content: space-between; margin-bottom: 18px; }
</style>
