function getInfo() {

    let url = document.getElementById("url").value;

    let formData = new FormData();
    formData.append("url", url);

    fetch("/info", {
        method: "POST",
        body: formData
    })
    .then(res => res.json())
    .then(data => {

        let options = `
            <option value="mp3">MP3 Audio</option>
        `;

        data.formats.forEach(f => {
            options += `
                <option value="${f.format_id}">
                    ${f.quality}
                </option>
            `;
        });

        document.getElementById("result").innerHTML = `
            <h2>${data.title}</h2>

            <img src="${data.thumbnail}" width="400">

            <form action="/download" method="POST">

                <input type="hidden"
                       name="url"
                       value="${url}">

                <select name="format">
                    ${options}
                </select>

                <button type="submit">
                    Download
                </button>

            </form>
        `;
    });
}