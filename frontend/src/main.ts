import { createApp } from 'vue'
import App from './App.vue'
import './style.css'
import InvestigationLab from './components/InvestigationLab.vue'

if (window.parent !== window && new URLSearchParams(location.search).has('tools')) {
  createApp(InvestigationLab, { guided:true }).mount('#app')
} else {
  createApp(App).mount('#app')
}
