import React from "react";

function CoefficientsRulesTab() {
    return (
        <div className="coefficients-tab">
            <h2>Coefficients Rules</h2>

            <section>
                <h3>Overview</h3>
                <p>
                    UEFA calculates a season coefficient for each national association based on
                    how all its clubs perform in UEFA competitions. The association ranking is
                    the sum of the last five seasons’ coefficients.
                </p>
            </section>

            <section>
                <h3>How a Season’s Coefficient Is Calculated</h3>
                <ul>
                    <li>All points earned by all clubs from a country are added.</li>
                    <li>Total points are divided by the number of clubs that participated that season.</li>
                </ul>
            </section>

            <section>
                <h3>Match Points</h3>
                <ul>
                    <li>Win (main round): 2 points</li>
                    <li>Draw (main round): 1 point</li>
                    <li>Defeat: 0 points</li>
                    <li>Qualifying win: 1 point</li>
                    <li>Qualifying draw: 0.5 points</li>
                </ul>
            </section>

            <section>
                <h3>Bonus Points</h3>
                <ul>
                    <li>Champions League: 1.5 points per advancement from Round of 16 onward</li>
                    <li>Europa League: 1 point per advancement</li>
                    <li>Conference League: 0.5 point per advancement</li>
                </ul>
            </section>

            <section>
                <h3>Special Rules</h3>
                <ul>
                    <li>Penalty shoot-outs do not count for coefficient points.</li>
                    <li>Coefficients calculated to three decimals (no rounding).</li>
                    <li>
                        If the format changes to single-leg ties, win/draw/loss points adjust (3/2/1 main
                        round; 1.5/1/0.5 in qualifying).
                    </li>
                    <li>
                        Ties in the 5-year ranking are decided by comparing the most recent season, then
                        the next, and so on.
                    </li>
                    <li>UEFA decides any undefined situations at its own discretion.</li>
                </ul>
            </section>

            <section>
                <h3>What Coefficients Affect</h3>
                <ul>
                    <li>Determines how many clubs a country gets in UEFA competitions.</li>
                    <li>Affects club seeding when country coefficient is used.</li>
                </ul>
            </section>
        </div>
    );
}

export default CoefficientsRulesTab;