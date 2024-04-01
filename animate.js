$(document).ready(
    function() {
        time = 0.0
        setInterval(requestSVG, 100);

        function requestSVG() { 
            $.ajax({
                type: "GET",
                url: "/svg",
                data: {time: time},
                success: function(data) {
                    console.log(data)
		    document.getElementById("svg").innerHTML = $(data).text()
                }
            });
            time += 0.1
        }
    }
)
