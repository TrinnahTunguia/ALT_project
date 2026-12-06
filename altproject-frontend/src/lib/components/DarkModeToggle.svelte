<script lang="ts">
    import { onMount } from "svelte";
    import { Button, Icon } from "m3-svelte";

    import DarkMode from "@ktibow/iconset-material-symbols/dark-mode";
    import LightMode from "@ktibow/iconset-material-symbols/light-mode";

    let isDark = $state(false);

    function applyTheme() {
        document.documentElement.style.colorScheme = isDark ? "dark" : "light";
    }

    function toggle() {
        isDark = !isDark;
        console.log(isDark);
        applyTheme();
        localStorage.setItem("theme", isDark ? "dark" : "light");
    }

    onMount(() => {
        const saved = localStorage.getItem("theme");

        if(saved)
            isDark = saved == "dark";
        else
            isDark = window.matchMedia("(prefers-color-scheme: dark)").matches;

        applyTheme();
    });
</script>

<Button variant="outlined" square={false} onclick={() => toggle()}>
    <div class="relateive inline-flex h-3 w-2 items-center justify-center">
        <div class={
            `absolute transition-all duration-300 ease-in-out ${
                isDark ? "translate-y-0 opacity-100" : "-translate-y-5 opacity-0"
            }`
        }>
            <Icon icon={DarkMode} />
        </div>
        <div class={
            `absolute transition-all duration-300 ease-in-out ${
                isDark ? "translate-y-5 opacity-0" : "translate-y-0 opacity-100"
            }`
        }>
            <Icon icon={LightMode} />
        </div>
    </div>
</Button>
