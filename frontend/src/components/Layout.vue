<template>
  <div class="team-tools-layout">
    <aside class="sidebar">
      <div class="logo">TeamTools</div>
      <nav class="nav-menu">
        <router-link to="/doc" class="nav-item" :class="{ active: $route.path === '/doc' }">
          <span class="nav-icon">📄</span>
          <span class="nav-text">文档转换</span>
        </router-link>
        <router-link to="/sql" class="nav-item" :class="{ active: $route.path === '/sql' }">
          <span class="nav-icon">💾</span>
          <span class="nav-text">SQL生成</span>
        </router-link>
        <router-link to="/print" class="nav-item" :class="{ active: $route.path === '/print' }">
          <span class="nav-icon">🖨️</span>
          <span class="nav-text">票版调试</span>
        </router-link>
        <router-link to="/schedule" class="nav-item" :class="{ active: $route.path === '/schedule' }">
          <span class="nav-icon">🗓️</span>
          <span class="nav-text">排期检查</span>
        </router-link>
      </nav>
    </aside>
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup lang="ts">
</script>

<style scoped>
.team-tools-layout {
  display: flex;
  height: 100vh;
  background: #f5f7fa;
}

.sidebar {
  width: 200px;
  background: #304156;
  color: #fff;
  display: flex;
  flex-direction: column;
}

.logo {
  padding: 20px;
  font-size: 20px;
  font-weight: bold;
  text-align: center;
  border-bottom: 1px solid #3d5266;
}

.nav-menu {
  flex: 1;
  padding: 10px 0;
}

.nav-item {
  display: flex;
  align-items: center;
  padding: 15px 20px;
  color: #bfcbd9;
  text-decoration: none;
  transition: all 0.3s;
}

.nav-item:hover,
.nav-item.active {
  background: #263445;
  color: #409eff;
}

.nav-icon {
  font-size: 18px;
  margin-right: 10px;
}

.nav-text {
  font-size: 14px;
}

.main-content {
  flex: 1;
  overflow: auto;
  padding: 20px;
}
</style>