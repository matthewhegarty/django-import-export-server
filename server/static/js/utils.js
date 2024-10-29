

function drop(event) {
    console.log("in drop()")
  if (!event.dataTransfer.items) return

  const formData = new FormData()

  for (let item of event.dataTransfer.items) {
    if (item.kind === 'file') {
      const file = item.getAsFile();
      if (file) {
        console.log("got file", file);
        formData.append('files', file)
      }
    }
  }
}
