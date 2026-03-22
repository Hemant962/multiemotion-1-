const wordList = require("an-array-of-english-words");

function isGibberish(text) {
    const words = text.toLowerCase().split(/\s+/);

    // Rule 1: Minimum length
    if (words.length < 2) return true;

    // Rule 2: English word ratio
    const validWords = words.filter(w => wordList.includes(w));
    if (validWords.length / words.length < 0.3) return true;

    // Rule 3: Vowel ratio
    const vowels = text.match(/[aeiou]/gi);
    if (!vowels || vowels.length / text.length < 0.2) return true;

    // Rule 4: Random characters
    if (/([a-z])\1{4,}/i.test(text)) return true;

    return false;
}

module.exports = { isGibberish };
