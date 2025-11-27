<template>
  <main class="page">
    <section class="panel">
      <header class="panel__header">
        <div>
          <h1>Coffee Machine</h1>
        </div>
        <button class="ghost" @click="refreshStatus" :disabled="busy">
          Refresh status
        </button>
      </header>

      <div class="grid">
        <article class="card">
          <h2>Drinks</h2>
          <p class="hint">Choose what to brew.</p>
          <div class="button-group">
            <button @click="brew('espresso')" :disabled="busy">
              Single Espresso
            </button>
            <button @click="brew('double-espresso')" :disabled="busy">
              Double Espresso
            </button>
            <button @click="brew('americano')" :disabled="busy">
              Americano
            </button>
          </div>
        </article>

        <article class="card">
          <h2>Fill containers</h2>
          <div class="fill-rows">
            <label>
              <span>Water to add (ml)</span>
              <input
                type="number"
                min="1"
                v-model.number="waterToAdd"
                placeholder="e.g. 250"
              />
              <button @click="fill('water')" :disabled="busy">
                Fill water
              </button>
            </label>
            <label>
              <span>Coffee to add (g)</span>
              <input
                type="number"
                min="1"
                v-model.number="coffeeToAdd"
                placeholder="e.g. 20"
              />
              <button @click="fill('coffee')" :disabled="busy">
                Fill coffee
              </button>
            </label>
          </div>
        </article>

        <article class="card status-card">
          <h2>Machine status</h2>
          <dl>
            <div>
              <dt>Water</dt>
              <dd>{{ status.water.level }} / {{ status.water.capacity }} ml</dd>
            </div>
            <div>
              <dt>Coffee</dt>
              <dd>
                {{ status.coffee.level }} / {{ status.coffee.capacity }} g
              </dd>
            </div>
          </dl>
        </article>

        <article class="card message-card">
          <h2>Messages</h2>
          <p v-if="messages.length === 0" class="hint">
            You will see API feedback here.
          </p>
          <ul v-else>
            <li v-for="(msg, idx) in messages" :key="idx">{{ msg }}</li>
          </ul>
        </article>
      </div>
    </section>
  </main>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import { api } from "./api";

const status = reactive({
  water: { level: 0, capacity: 0 },
  coffee: { level: 0, capacity: 0 },
});

const messages = ref([]);
const waterToAdd = ref(250);
const coffeeToAdd = ref(20);
const busy = ref(false);

function remember(text) {
  messages.value = [text, ...messages.value].slice(0, 5);
}

function syncStatus(snapshot) {
  Object.assign(status.water, snapshot.water);
  Object.assign(status.coffee, snapshot.coffee);
}

async function runWithSpinner(task) {
  busy.value = true;
  try {
    await task();
  } finally {
    busy.value = false;
  }
}

const refreshStatus = () =>
  runWithSpinner(async () => {
    const latest = await api.status();
    syncStatus(latest);
    remember("Status updated");
  }).catch((error) => remember(error.message));

const brew = (type) =>
  runWithSpinner(async () => {
    const response = await api.brew(type);
    syncStatus(response.status);
    remember(response.message);
  }).catch((error) => remember(error.message));

const fill = (kind) => {
  const amount = kind === "water" ? waterToAdd.value : coffeeToAdd.value;
  if (!amount || amount <= 0) {
    remember("Please enter a value greater than 0");
    return;
  }

  const action =
    kind === "water"
      ? () => api.fillWater(amount)
      : () => api.fillCoffee(amount);

  runWithSpinner(async () => {
    const response = await action();
    syncStatus(response.status);
    remember(response.message);
  }).catch((error) => remember(error.message));
};

onMounted(() => {
  refreshStatus();
});
</script>
