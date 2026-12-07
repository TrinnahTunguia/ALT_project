<script lang="ts">
    const vowels = [
        { label: 'a', char: 'ᜀ' },
        { label: 'i / e', char: 'ᜁ' },
        { label: 'o / u', char: 'ᜂ' }
    ];

    const consonants = [
        { label: 'ka', char: 'ᜃ' },
        { label: 'ga', char: 'ᜄ' },
        { label: 'nga', char: 'ᜅ' },
        { label: 'ta', char: 'ᜆ' },
        { label: 'da', char: 'ᜇ' },
        { label: 'na', char: 'ᜈ' },
        { label: 'pa', char: 'ᜉ' },
        { label: 'ba', char: 'ᜊ' },
        { label: 'ma', char: 'ᜋ' },
        { label: 'ya', char: 'ᜌ' },
        { label: 'la', char: 'ᜎ' },
        { label: 'wa', char: 'ᜏ' },
        { label: 'sa', char: 'ᜐ' },
        { label: 'ha', char: 'ᜑ' }
    ];

    const diacritics = [
        { label: 'i / e kudlit', char: 'ᜒ' },
        { label: 'o / u kudlit', char: 'ᜓ' },
        { label: 'virama (pamudpod)', char: '᜔' }
    ];

    let output = $state('');

    function addChar(char: string) {
        output += char;
    }

    function backspace() {
        output = output.slice(0, -1);
    }

    function clearAll() {
        output = '';
    }
</script>

<div class="keyboard-container">
    <div class="keyboard">
        <section class="key-section">
            <h2>Vowels</h2>
            <div class="key-row">
                {#each vowels as vowel}
                    <button class="filled-button" onclick={() => addChar(vowel.char)}>
                        {vowel.char} <span class="label">{vowel.label}</span>
                    </button>
                {/each}
            </div>
        </section>

        <section class="key-section">
            <h2>Consonants</h2>
            <div class="key-grid">
                {#each consonants as consonant}
                    <button class="filled-button" onclick={() => addChar(consonant.char)}>
                        {consonant.char} <span class="label">{consonant.label}</span>
                    </button>
                {/each}
            </div>
        </section>

        <section class="key-section">
            <h2>Diacritics (Kudlit)</h2>
            <div class="key-row">
                {#each diacritics as diacritic}
                    <button class="filled-button" onclick={() => addChar(diacritic.char)}>
                        {diacritic.char} <span class="label">{diacritic.label}</span>
                    </button>
                {/each}
            </div>
        </section>

        <!-- Actions -->
        <section class="key-section actions">
            <button class="filled-button action" onclick={backspace}>⌫ Backspace</button>
            <button class="filled-button action" onclick={clearAll}>Clear</button>
            <button class="filled-button action" onclick={() => addChar(' ')}>Space</button>
        </section>
    </div>
</div>

<style>
/* Basic reset and layout */
:global(body) {
    margin: 0;
    font-family: system-ui, -apple-system, sans-serif;
    background: #f5f5f5;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
}

.keyboard-container {
    max-width: 900px;
    width: 100%;
    padding: 1.5rem;
    background: white;
    border-radius: 1.5rem;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
}

h1 {
    text-align: center;
    margin-top: 0;
    color: #1e1e1e;
}

h2 {
    font-size: 1rem;
    margin: 0 0 0.5rem 0;
    color: #444;
    border-bottom: 1px solid #eee;
    padding-bottom: 0.25rem;
}

/* Output area */
.output-area {
    margin-bottom: 1.5rem;
}

textarea {
    width: 100%;
    padding: 1rem;
    font-size: 1.5rem;
    font-family: 'Noto Sans Tagalog', 'Segoe UI', sans-serif;
    border: 1px solid #ddd;
    border-radius: 0.75rem;
    resize: vertical;
    background: #fafafa;
    box-sizing: border-box;
}

/* Keyboard sections */
.key-section {
    margin-bottom: 1.25rem;
}

.key-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
}

.key-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
    gap: 0.5rem;
}

/* Filled button style (simulating a UI library's Button variant="filled") */
.filled-button {
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 0.6rem 0.8rem;
    background-color: #1e1e1e; /* filled background */
    color: white;
    border: none;
    border-radius: 0.75rem;
    font-size: 1.2rem;
    font-weight: 500;
    cursor: pointer;
    transition: background-color 0.15s, transform 0.1s;
    box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
    line-height: 1.2;
    min-height: 4rem;
}

.filled-button:hover {
    background-color: #333;
}

.filled-button:active {
    transform: scale(0.97);
}

.filled-button .label {
    font-size: 0.7rem;
    font-weight: 400;
    opacity: 0.8;
    margin-top: 0.2rem;
}

/* Action buttons */
.actions {
    display: flex;
    gap: 0.75rem;
    flex-wrap: wrap;
    border-top: 1px solid #eee;
    padding-top: 1rem;
}

.filled-button.action {
    flex: 1;
    flex-direction: row;
    gap: 0.4rem;
    font-size: 1rem;
    min-height: auto;
    background-color: #3b3b3b;
}

.filled-button.action:hover {
    background-color: #555;
}

/* Responsive adjustments */
@media (max-width: 500px) {
    .key-grid {
        grid-template-columns: repeat(2, 1fr);
    }

    .filled-button {
        font-size: 1rem;
        padding: 0.5rem;
    }

    .filled-button .label {
        font-size: 0.6rem;
    }
}
</style>
