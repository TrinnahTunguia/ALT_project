<script lang="ts">
    import { Button, ConnectedButtons, Card, TextFieldMultiline, Divider, BottomSheet, Icon, addBadge, pathFlower, pathBurst, pathSoftBurst } from "m3-svelte";
    import DarkModeToggle from "#lib/components/DarkModeToggle.svelte";
    import Keyboard from "#lib/components/Keyboard.svelte";
    import CandidateList from "@ktibow/iconset-material-symbols/list";

    const API_URL = "http://127.0.0.1:8000"

    const TransliterationMode = {
        FilToBay: 0,
        BayToFil: 1,
    };

    let currentMode = $state(TransliterationMode.FilToBay);
    let previousMode = TransliterationMode.FilToBay;
    let userText = $state("");
    let machineText = $state("");
    let top_k = $state(5);
    let candidates = $state([]);
    let openCandidates = $state(false);
    let spinSvg = $state(0);

    function setMachineText(text: string) {
        openCandidates = false;
        machineText = text;
    }

    function handleCandidateClick() {
        openCandidates = !openCandidates;

        if(openCandidates)
            spinSvg = 90;
        else
            spinSvg = 0;
    }

    async function transliterate(text: string) {
        const endpoint = (currentMode == TransliterationMode.FilToBay ?
            "filipino-to-baybayin" : "baybayin-to-filipino");
        const body = (
            currentMode == TransliterationMode.FilToBay ? {
                text: text,
            } : {
                text: text,
                top_k: top_k,
            }
        );

        const r = await fetch(`${API_URL}/api/${endpoint}`, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(body)
        });

        if(!r.ok) {
            return;
        }

        if(currentMode == TransliterationMode.FilToBay) {
            const transliterated = await r.json();

            machineText = transliterated.result;
        } else {
            const transliterated = await r.json();

            candidates = transliterated.candidates ?? [];
            machineText = transliterated.candidates[0]?.[0] ?? "";
        }
    }

    $effect.pre(() => {
        if(currentMode == previousMode)
            return;

        previousMode = currentMode;
        userText = machineText;
    });

    $effect(() => {
        if(userText.trim().length == 0) {
            machineText = "";
            candidates = [];
            return;
        }

        transliterate(userText);
    });
</script>

<header>
    <div class="flex items-center justify-center p-2 md:p-3">
        <span class="text-xl p-2 font-bold">
            Baybayin <span class="text-m3-color">Transliteration</span>
        </span>

        <span class="ml-auto">
            <DarkModeToggle />
        </span>
    </div>
</header>

<div class="p-2 flex flex-col items-center justify-center">

    <div class="h-10"></div>

    <div class="w-full max-w-5xl">
        <Card variant="filled">
            <div class="w-full grid grid-cols-[1fr_auto_1fr] items-center justify-center">
                <div></div>
                <div class="w-80 md:w-100 text-center">
                    <ConnectedButtons>
                        <Button
                            size="m"
                            label
                        >
                            <input
                                type="radio"
                                value={TransliterationMode.FilToBay}
                                bind:group={currentMode}
                            />Filipino to Baybayin
                        </Button>
                        <Button
                            size="m"
                            label
                        >
                            <input
                                type="radio"
                                value={TransliterationMode.BayToFil}
                                bind:group={currentMode}
                            />Baybayin to Filipino
                        </Button>
                    </ConnectedButtons>
                </div>
                <div class="flex justify-end px-5">
                    {#if currentMode == TransliterationMode.BayToFil}
                        <button class="m3-container m3-layer cursor-pointer" onclick={() => handleCandidateClick()}>
                            <div class="relative inline-flex h-3 w-2 items-center justify-center">
                                <svg
                                    class="absolute w-10 h-10 starting:rotate-90 rotate-0 transition-transform duration-500"
                                    style="transform: rotate({spinSvg}deg);"
                                    viewBox={"0 0 380 380"}
                                >
                                    <path d={pathSoftBurst} fill="var(--m3c-primary)" />
                                </svg>
                                <Icon class="relative z-10" color="var(--m3c-surface-container-low)" icon={addBadge(CandidateList, candidates.length)} size={18} />
                            </div>
                        </button>
                    {/if}
                </div>
            </div>

            <div class="w-full flex flex-row flex-wrap items-stretch gap-2 p-3">
                <div class="flex-1 field-wrapper">
                    <TextFieldMultiline
                        label={(currentMode == TransliterationMode.FilToBay) ? "Filipino" : "Baybayin"}
                        bind:value={userText}
                    />
                </div>
                <div class="flex-1 field-wrapper">
                    <TextFieldMultiline
                        label={(currentMode == TransliterationMode.FilToBay) ? "Baybayin" : "Filipino"}
                        bind:value={machineText}
                        readonly
                    />
                </div>
            </div>
        </Card>
        <Keyboard bind:output={userText} />
    </div>
</div>

{#if openCandidates}
    <BottomSheet close={() => handleCandidateClick()}>
        {#if candidates.length == 0}
            <span>No transliterations yet!</span>
        {/if}
        <div class="flex flex-col p-2">
            <div class="flex flex-col gap-2">
                {#each candidates as [word, prob], i}
                    <button
                        type="button"
                        style:transition-delay={`${50 * i}ms`}
                        class="transition-all duration-500 starting:-translate-x-5 translate-x-0 m3-container m3-layer lines-2 p-1 px-5 rounded-md cursor-pointer"

                        onclick={() => setMachineText(word)}
                    >
                        <div class="text-lg w-full text-left">
                            {word}

                            <div class="text-sm opacity-80 font-bold">{Math.round(parseFloat(prob) * 1000) / 1000}</div>
                        </div>
                    </button>
                    {#if i < (candidates.length - 1)}
                        <Divider />
                    {/if}
                {/each}
            </div>
        </div>
    </BottomSheet>
{/if}

<style>
    .field-wrapper :global(.m3-container) {
        display: flex;
        width: 100%;
        min-height: 15rem;
    }
    .field-wrapper :global(textarea) {
        width: 100%;
    }
    .field-wrapper :global(textarea) {
        background-color: var(--m3c-surface-container-low);
        border-radius: 0.75rem;
        padding-top: 2rem;
        font-size: 1.125rem;
        line-height: 1.6;
    }
    .field-wrapper :global(label) {
        top: 0.85rem;
        translate: 0 0;
    }
    .field-wrapper :global(.layer::after) {
        display: none;
    }
    .field-wrapper :global(.layer) {
        background-color: transparent;
        opacity: 0;
        pointer-events: none;
    }
    .text-m3-color {
        color: var(--m3c-primary);
    }
</style>
