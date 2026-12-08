<script lang="ts">
    import { Button, Card, Icon } from "m3-svelte";
    import Backspace from "@ktibow/iconset-material-symbols/backspace";

    let { output = $bindable() } = $props();

    const consonants = [
        { label: 'ka', char: 'ᜃ' },
        { label: 'ga', char: 'ᜄ' },
        { label: 'nga', char: 'ᜅ' },
        {},
        { label: 'ta', char: 'ᜆ' },
        { label: 'da', char: 'ᜇ' },
        { label: 'na', char: 'ᜈ' },
        { label: 'pa', char: 'ᜉ' },
        { label: 'ba', char: 'ᜊ' },
        { label: 'ma', char: 'ᜋ' },
        {},
        { label: 'ya', char: 'ᜌ' },
        { label: 'la', char: 'ᜎ' },
        { label: 'wa', char: 'ᜏ' },
        { label: 'a', char: 'ᜀ' },
        { label: 'i / e', char: 'ᜁ' },
        { label: 'o / u', char: 'ᜂ' },
        {},
        { label: 'sa', char: 'ᜐ' },
        { label: 'ha', char: 'ᜑ' },
    ];

    const diacritics = $state([
        { label: '', char: '' },
        { label: '', char: '' },
        { label: '', char: '' }
    ]);

    let pending = "";

    function addChar(label: string, char: string) {
        if(char.length == 0)
            return;

        console.log(char + " " + char.length);
        if(char.length == 2) {
            pending = "";

            for(let i = 0; i < diacritics.length; i++) {
                diacritics[i].label = "";
                diacritics[i].char = "";
            }

            output += char[1];
            return;
        }
        output += char;
        pending = char;

        const c = label[0];
        diacritics[0].label = `${c}i/${c}e`;
        diacritics[0].char = char + "\u{1712}";
        diacritics[1].label = `${c}o/${c}u`;
        diacritics[1].char = char + "\u{1713}";
        diacritics[2].label = `${c}`;
        diacritics[2].char = char + "\u{1714}";
    }

    function backspace() {
        output = output.slice(0, -1);
    }
</script>

<div class="flex items-center justify-center py-2">
    <Card variant="elevated">
    <div class="p-2 max-w-200">
        <div class="grid grid-cols-7 grid-rows-3 gap-2">
            {#each consonants as consonant, i}
                {#if i % 7 == 3}
                    <Button variant="outlined" square={true} onclick={() => addChar("", diacritics[Math.round(i / 7)].char)}>
                        {diacritics[Math.round(i / 7)].char}
                    </Button>
                {:else}
                    <Button variant="outlined" square={true} onclick={() => addChar(consonant.label, consonant.char)}>
                        {consonant.char}
                    </Button>
                {/if}
            {/each}

            <Button onclick={backspace}>
                <Icon icon={Backspace} />
            </Button>
        </div>
    </div>
    </Card>
</div>
