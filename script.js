const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const recognition = new SpeechRecognition();
recognition.lang = 'pt-BR';
recognition.continuous = true;
recognition.interimResults = true;

const synth = window.speechSynthesis;

const button = document.querySelector('button');
const textarea = document.querySelector('textarea');
const resDiv = document.querySelector('div');
let isRecording = false;



button.onclick = () => {
  if (isRecording) {
    isRecording = false;
    recognition.stop();

    // "Aquece" o synth durante a interação do usuário
    const warmup = new SpeechSynthesisUtterance('');
    synth.speak(warmup);

    button.textContent = 'Gravar';
    button.classList.remove('opacity-50');
    return;
  }

  recognition.start();
  button.textContent = 'Aperte para Parar de Gravar';
  button.classList.add('opacity-50');
}

button.onmouseout = () => {

}


recognition.onstart = () => isRecording = true;
recognition.onresult = event => textarea.textContent = event.results[0][0].transcript;
recognition.onend = async () => {
  await handlePrompt();
};
recognition.onerror = (event) => console.log('Error occurred in recognition: ' + event.error);


async function handlePrompt() {
  const prompt = textarea.value;

  const response = await fetch('https://n8n.dizelequefez.com.br/webhook/agenda', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ prompt }),
  })

  const data = await response.json();

  // Cancela qualquer fala anterior (evita travamento)
  synth.cancel();

  const utterance = new SpeechSynthesisUtterance(data[0].output);
  utterance.lang = 'pt-BR';

  // Debug para verificar se está funcionando
  utterance.onstart = () => console.log('Começou a falar');
  utterance.onend = () => console.log('Terminou de falar');
  utterance.onerror = (e) => console.log('Erro no synth:', e.error);

  synth.speak(utterance);
  // console.log('Response from server:', data);
  // resDiv.textContent = data[0].output;

}