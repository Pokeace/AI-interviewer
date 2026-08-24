const CONFIG_API = {
    HTTP_URL: import.meta.env.VITE_API_URL ?? (import.meta.env.DEV ? 'http://127.0.0.1:8000' : ''),
    VAD_URL: import.meta.env.VITE_VAD_URL ?? (import.meta.env.DEV ? '/vad/' : '/static/frontend/vad/'),
}

export default CONFIG_API
