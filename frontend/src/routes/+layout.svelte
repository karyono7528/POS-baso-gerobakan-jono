<script>
  import { onMount } from 'svelte';
  import { page } from '$app/state';
  import { afterNavigate, goto } from '$app/navigation';
  import { api } from '#lib/api.js';
  import { user, authReady, clearSession } from '#lib/stores/auth.js';
  import '../app.css';

  const ownerLinks = [
    { href: '/kasir', label: 'Kasir', icon: '▣' },
    { href: '/admin/menu', label: 'Menu', icon: '◫' },
    { href: '/admin/stok', label: 'Stok', icon: '▤' },
    { href: '/admin/laporan', label: 'Laporan', icon: '▥' }
  ];
  const cashierLinks = [{ href: '/kasir', label: 'Kasir', icon: '▣' }];
  let currentPath = page.url.pathname;
  $: publicRoute = ['/login', '/403'].includes(currentPath);
  $: isOrder = currentPath.startsWith('/orders/');

  function enforceRole(profile) {
    const ownerOnly = currentPath.startsWith('/admin/');
    if ($authReady && ownerOnly && profile?.peran !== 'PEMILIK') goto('/403');
  }

  afterNavigate(() => {
    currentPath = page.url.pathname;
    enforceRole($user);
  });

  onMount(async () => {
    if (!localStorage.getItem('baso_access_token')) {
      clearSession();
      if (!publicRoute) goto('/login');
      return;
    }
    try {
      const profile = await api.me();
      const currentUser = profile.user || profile;
      user.set(currentUser);
      authReady.set(true);
      enforceRole(currentUser);
    } catch {
      clearSession();
      if (!publicRoute) goto('/login');
    }
  });

  onMount(() => {
    const handleUnauthorized = () => goto('/login');
    window.addEventListener('baso:unauthorized', handleUnauthorized);
    return () => window.removeEventListener('baso:unauthorized', handleUnauthorized);
  });

  async function logout() {
    try { await api.logout(); } catch { /* local logout remains available if API is offline */ }
    clearSession();
    goto('/login');
  }
</script>

<svelte:head>
  <title>{page.data.title ? `${page.data.title} · Baso Gerobakan Jono` : 'Baso Gerobakan Jono'}</title>
  <meta name="description" content="Point of sale dan operasional Baso Gerobakan Jono" />
</svelte:head>

{#if publicRoute || isOrder}
  <slot />
{:else if $authReady}
  {#if $user}
    <div class="app-shell">
      <aside class="sidebar">
        <a class="brand" href="/kasir"><span class="brand-mark">BJ</span><span><strong>Baso Jono</strong><small>POS & Operasional</small></span></a>
        <p class="nav-caption">MENU UTAMA</p>
        <nav aria-label="Navigasi utama">
          {#each ($user.peran === 'PEMILIK' ? ownerLinks : cashierLinks) as item}
            <a class:active={currentPath === item.href || currentPath.startsWith(`${item.href}/`)} href={item.href}>
              <span aria-hidden="true">{item.icon}</span>{item.label}
            </a>
          {/each}
        </nav>
        <div class="sidebar-bottom">
          <div class="profile"><span class="avatar">{($user.username || 'U').slice(0, 1).toUpperCase()}</span><span><strong>{$user.username}</strong><small>{$user.peran}</small></span></div>
          <button class="logout" onclick={logout}>Keluar <span aria-hidden="true">↗</span></button>
        </div>
      </aside>
      <main class="main-content"><slot /></main>
    </div>
  {:else}
    <slot />
  {/if}
{:else}
  <div class="loading-screen" aria-label="Memuat aplikasi">Memuat sesi…</div>
{/if}
