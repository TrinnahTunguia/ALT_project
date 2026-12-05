<script lang="ts">
    import { Button, ConnectedButtons, Card, TextFieldMultiline } from "m3-svelte";

    const TransliterationMode = {
        FilToBay: 0,
        BayToFil: 1,
    };

    let currentMode = $state(TransliterationMode.FilToBay);
    let userText = $state("");
</script>

<div class="p-2 w-full flex items-center justify-center">
    <div class="w-full max-w-5xl">
    <Card variant="filled">
        <div class="w-full flex items-center justify-center">
            <div class="w-[50%]">
                <ConnectedButtons>
                    <Button size="m" label><input type="radio" value={TransliterationMode.FilToBay} bind:group={currentMode} />Filipino to Baybayin</Button>
                    <Button size="m" label><input type="radio" value={TransliterationMode.BayToFil} bind:group={currentMode} />Baybayin to Filipino</Button>
                </ConnectedButtons>
            </div>
        </div>

        <div class="w-full flex flex-row flex-wrap items-stretch gap-2 p-3">
            <div class="flex-1 field-wrapper">
                <TextFieldMultiline label="Filipino" bind:value={userText} />
            </div>
            <div class="flex-1 field-wrapper">
                <TextFieldMultiline label="Baybayin" bind:value={userText} readonly />
            </div>
        </div>
    </Card>
    </div>
</div>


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
</style>
