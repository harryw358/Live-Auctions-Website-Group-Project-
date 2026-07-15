document.addEventListener("DOMContentLoaded", function() {
    const searchInput = document.getElementById("search-input");
    const searchResults = document.getElementById("search-results");

    searchInput.addEventListener("keyup", function() {
        const query = searchInput.value.trim();

        if (query.length > 2) { // start searching after 3 characters
            console.log("Search query: " + query);
            fetch(`/search?q=${query}`)
                .then(response => response.text()) // get HTML response
                .then(data => {
                    console.log("Search results data: " + data);
                    searchResults.innerHTML = data // inject search results into html search results div element
                });
        } else {
            searchResults.innerHTML = ""; // clear the results if search input is empty
        }
    });
});