/**
 * All of the words on the site live here — edit freely.
 * ข้อความทั้งหมดของเว็บอยู่ในไฟล์นี้ แก้ไขได้เลย
 */

export const BIRTHDAY = {
  /** The birthday moment: 26 Dec 2026, 00:00 in Asia/Bangkok (UTC+7). */
  isoBangkok: '2026-12-26T00:00:00+07:00',
  /** Same instant in UTC — used for all calculations. */
  utcMs: Date.UTC(2026, 11, 25, 17, 0, 0),
  timeZone: 'Asia/Bangkok',
  shortDate: '26.12.2026',
}

export const content = {
  welcome: {
    label: 'N° 01 — Welcome',
    kicker: 'A little world made just for you',
    name: 'CHOMPOO',
    date: '26 DECEMBER 2026',
    tagline: 'Someone made something special for you.',
    button: 'ENTER THE SURPRISE',
  },

  countdown: {
    label: 'The countdown',
    before: 'Until your birthday',
    units: { days: 'Days', hours: 'Hours', minutes: 'Minutes', seconds: 'Seconds' },
    todayTitle: 'Today is your day',
    todaySub: 'วันนี้เป็นวันของน้องชมนะ',
    afterTitle: 'Birthday celebrated',
    afterSub: `· ${BIRTHDAY.shortDate}`,
    bangkokPrefix: 'Bangkok',
  },

  hero: {
    label: 'N° 02 — The Celebration',
    title: 'Happy Birthday',
    subtitle: 'To the sweetest girl, Nong Chompoo.',
    thaiTitle: 'สุขสันต์วันเกิดนะน้องชม',
    thaiBody: 'วันนี้เป็นวันของคนเก่งและคนน่ารักที่สุดอีกหนึ่งคนแล้วนะ',
    button: "Let's Celebrate",
  },

  wish: {
    label: 'N° 03 — Make a Wish',
    title: 'Before you make another wish...',
    subtitle: "Don't forget to wish for something wonderful.",
    makeWish: 'Make a Wish',
    closeEyes: 'Close your eyes… and make a wish.',
    closeEyesThai: 'หลับตาแล้วอธิษฐานในใจนะ',
    blow: 'Blow the Candles',
    done: 'May all your wishes come true.',
    doneThai: 'ขอให้ทุกคำอธิษฐานเป็นจริงนะ',
    reset: 'Light again',
  },

  gift: {
    label: 'N° 04 — A Little Gift',
    title: "There's one more thing for you...",
    subtitle: 'Are you curious?',
    button: 'OPEN YOUR GIFT',
    surprise: 'Surprise!',
    surpriseBody: 'You deserve all the beautiful things in this world.',
    hint: 'Tap the box — it wants to be opened',
  },

  letter: {
    label: 'N° 05 — A Letter For You',
    title: 'A letter, sealed with care',
    to: 'To: My Nong Chompoo',
    note: "Open when you're ready.",
    open: 'Open the Letter',
    reread: 'Read it again',
    close: 'Close letter',
    /** Keep the blank lines — each paragraph is separated by an empty line. */
    body: `ถึงน้องชมมม

สุขสันต์วันเกิดนะคับบบ 🎂

โตขึ้นอีกปีแล้วนะะ ตอนนี้เรียกน้องชมพู่ไม่ได้แล้วด้วย เพราะอายุเท่ากันแล้วเนี่ย ปีนี้ก็ขอให้เป็นปีที่ใจดีกับน้องชมมากๆ เลย ขอให้มีแต่เรื่องดีๆ เข้ามาในชีวิต ไม่ว่าจะตั้งใจทำอะไรไว้ก็ขอให้สมหวังทุกอย่างเลยนะ

ขอให้ได้กินของอร่อยๆ บ่อยๆ ได้ไปเที่ยวในที่ที่อยากไป เจอแต่ผู้คนที่น่ารัก และมีรอยยิ้มในทุกๆ วันเลยนะ

แล้วก็ขอให้ปีนี้ไม่ค่อยมีเรื่องให้ปวดหัวนะ แต่ถ้าอยากปวดหัวก็ปวดหัวกับคนที่ชอบแกล้งน้องชมคนนี้ก็พอ 55555

อย่าลืมดูแลตัวเองดีๆ ด้วยนะ พักผ่อนเยอะๆ อย่าดื้อเกินไป แล้วก็อย่าลืมยิ้มเยอะๆ เพราะเวลาน้องชมยิ้มมันน่ารักมากจริงๆ

จริงๆ เว็บนี้ตั้งใจทำให้มากๆ เลยนะ อยากทำให้ดีกว่านี้ด้วยซ้ำ แต่ไม่ค่อยมีรูปกับยังไม่รู้จักน้องชมดีพอเลย หวังว่าจะชอบของขวัญชิ้นเล็กๆ ชิ้นนี้นะคับ

สุดท้ายนี้ ขอให้วันเกิดปีนี้เป็นอีกหนึ่งวันที่น่าจดจำ ขอให้ได้พบเจอแต่ความสุข และขอให้ทุกวันหลังจากนี้มีแต่เรื่องที่ทำให้หัวใจพองโตนะ

ขอบคุณที่เข้ามาเป็นความน่ารักของปีนี้นะคับ

Happy Birthday, Nong Chompoo. 🤍

With love,
Someone who thinks you're special.`,
  },

  finale: {
    label: 'N° 06 — One Last Thing',
    title: 'One last thing...',
    body: 'Thank you for being one of the sweetest parts of this year.',
    thai: 'ขอบคุณที่เข้ามาเป็นความน่ารักของปีนี้นะ',
    name: 'Happy Birthday, Chompoo.',
    date: BIRTHDAY.shortDate,
    button: 'Replay Your Surprise',
  },

  music: {
    playing: 'Playing · Original piano',
    playingFile: 'Playing · Piano',
    paused: 'Paused',
    loading: 'Loading…',
    unavailable: 'Music unavailable',
    idle: 'Music',
    play: 'Play music',
    pause: 'Pause music',
    volume: 'Music volume',
  },
}
