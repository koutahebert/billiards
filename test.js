$(document).ready(
    function() {
        /*
        $("circle").click(
            function() {
                if ($(this).css("fill") == "rgb(255, 255, 255)")
                    this.remove();
            }
        )
        */
        var dragging = false;
        var x = 0;
        var y = 0;
        $("circle").mousedown(
            function(event) {
                if ($(this).css("fill") == "rgb(255, 255, 255)") {
                    x = parseInt($(this).css("cx"));
                    y = parseInt($(this).css("cy"));
                    dragging = true;
                }
            }
        );

        $("svg").mousemove(
            function(event) {
                if (dragging) {
                    drawLine(x, y, event.pageX, event.pageY);
                }
            }
        )
        
        $("svg").mouseup(
            function(event) {
                if (dragging) {
                    dragging = false;
                    $("svg").find("line").remove();

                    // get pos of mouse, calculate initial vel & acc of cue ball
                    // pos on table
                    var diffX = x - (event.pageX * 1.92857143)
                    var diffY = y - (event.pageY * 1.96363636)

                    var dx = diffX
                    var dy = diffY
                    
                    $.ajax({
                        type: "POST",
                        url: "/takeshot",
                        data: {dx: dx, dy: dy},
                        success: function() {
                            window.location.reload();
                        }
                    });

                    //refresh?
                }
            }
        );

        function drawLine(x, y, endX, endY) {
            $("svg").find("line").remove()
            $(SVG("line"))
                .attr("x1", x)
                .attr("y1", y)
                .attr("x2", endX * 1.92857143)
                .attr("y2", endY * 1.96363636)
                .attr('style', 'stroke:red;stroke-width:12')
                .appendTo($("svg"));
        }

        function SVG(tag) {
            return document.createElementNS("http://www.w3.org/2000/svg", tag);
        }
    }
);