// Playback for the figures: the released excerpt through an <audio> element (which can change
// speed with or without the pitch), and arrays of 8 kHz samples through Web Audio. One player
// sounds at a time.

interface Stoppable {
  pause(): void;
}
let sounding: Stoppable | undefined;
const claim = (player: Stoppable): void => {
  if (sounding !== player) sounding?.pause();
  sounding = player;
};

/** The excerpt as released: Ogg Opus, or AAC where Opus does not play. */
export class FilePlayer {
  playing = $state(false);
  time = $state(0);
  duration = $state(20);
  failed = $state(false);
  #audio: HTMLAudioElement | undefined;
  #frame = 0;
  #rate = 1;
  #keepPitch = false;

  #element(): HTMLAudioElement {
    if (this.#audio) return this.#audio;
    const audio = new Audio();
    audio.preload = "auto";
    audio.src = audio.canPlayType('audio/ogg; codecs="opus"')
      ? "/audio/fig1-excerpt.opus"
      : "/audio/fig1-excerpt.m4a";
    audio.addEventListener("loadedmetadata", () => {
      if (Number.isFinite(audio.duration)) this.duration = audio.duration;
    });
    audio.addEventListener("ended", () => {
      this.playing = false;
      this.time = 0;
    });
    audio.addEventListener("error", () => {
      this.failed = true;
      this.playing = false;
    });
    this.#audio = audio;
    this.#apply();
    return audio;
  }

  #apply(): void {
    if (!this.#audio) return;
    this.#audio.playbackRate = this.#rate;
    this.#audio.preservesPitch = this.#keepPitch;
  }

  /** `keepPitch` false is a turntable (pitch follows the speed), true is key lock. */
  setSpeed(rate: number, keepPitch: boolean): void {
    this.#rate = rate;
    this.#keepPitch = keepPitch;
    this.#apply();
  }

  #follow = (): void => {
    if (!this.#audio || !this.playing) return;
    this.time = this.#audio.currentTime;
    this.#frame = requestAnimationFrame(this.#follow);
  };

  play(): void {
    claim(this);
    const audio = this.#element();
    this.#apply();
    void audio.play().then(
      () => {
        this.playing = true;
        this.#follow();
      },
      () => {
        this.playing = false;
      },
    );
  }

  pause(): void {
    this.#audio?.pause();
    this.playing = false;
    cancelAnimationFrame(this.#frame);
  }

  toggle(): void {
    if (this.playing) this.pause();
    else this.play();
  }

  seek(seconds: number): void {
    this.time = seconds;
    this.#element().currentTime = seconds;
  }
}

/** Samples at 8 kHz, as the fingerprinter receives them. */
export class SamplePlayer {
  playing = $state(false);
  time = $state(0);
  #context: AudioContext | undefined;
  #source: AudioBufferSourceNode | undefined;
  #samples: Float32Array | undefined;
  #startedAt = 0;
  #offset = 0;
  #frame = 0;
  readonly rate: number;

  constructor(rate = 8000) {
    this.rate = rate;
  }

  get duration(): number {
    return this.#samples ? this.#samples.length / this.rate : 0;
  }

  /** Replaces what is played; a playing player carries on from the same moment. */
  load(samples: Float32Array): void {
    const resume = this.playing;
    if (resume) this.pause();
    this.#samples = samples;
    if (resume) this.play();
  }

  #follow = (): void => {
    if (!this.#context || !this.playing) return;
    this.time = Math.min(this.duration, this.#offset + this.#context.currentTime - this.#startedAt);
    this.#frame = requestAnimationFrame(this.#follow);
  };

  play(): void {
    if (!this.#samples) return;
    claim(this);
    this.#context ??= new AudioContext();
    void this.#context.resume();
    const buffer = this.#context.createBuffer(1, this.#samples.length, this.rate);
    // Loud masters exceed full scale after the downmix; leave room.
    const scaled = Float32Array.from(this.#samples, (value) => value * 0.6);
    buffer.copyToChannel(scaled, 0);
    const source = this.#context.createBufferSource();
    source.buffer = buffer;
    source.connect(this.#context.destination);
    if (this.time >= this.duration - 0.05) this.time = 0;
    this.#offset = this.time;
    this.#startedAt = this.#context.currentTime;
    source.onended = () => {
      if (this.#source !== source) return;
      this.playing = false;
      this.time = 0;
      cancelAnimationFrame(this.#frame);
    };
    source.start(0, this.#offset);
    this.#source = source;
    this.playing = true;
    this.#follow();
  }

  pause(): void {
    const source = this.#source;
    this.#source = undefined;
    source?.stop();
    this.playing = false;
    cancelAnimationFrame(this.#frame);
  }

  toggle(): void {
    if (this.playing) this.pause();
    else this.play();
  }

  seek(seconds: number): void {
    const resume = this.playing;
    if (resume) this.pause();
    this.time = seconds;
    if (resume) this.play();
  }
}
