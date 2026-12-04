*** Settings ***
Resource          resource.robot
Suite Setup       Open And Configure Browser
Suite Teardown    Close Browser
Test Setup        Reset Database


*** Test Cases ***
Fetch Article By DOI
    Fetch DOI    10.1145/356635.356640

    Get Property    input[name="title"]      value    ==    Structured Programming with go to Statements
    Get Property    input[name="author"]     value    ==    Knuth, Donald E.
    Get Property    input[name="journal"]    value    ==    ACM Computing Surveys
    Get Property    input[name="year"]       value    ==    1974

    Fill Text    input[name="cite_key"]    knuth1974
    Click    button >> text="Create"
    Reference Should Be Listed    knuth1974

Unknown DOI Shows Error
    Fetch DOI    10.9999/does-not-exist
    Page Should Contain    DOI not found


*** Keywords ***
Fetch DOI
    [Arguments]    ${doi}
    Go To    ${HOME_URL}/create_reference
    Fill Text    input[name="doi"]    ${doi}
    Click    button >> text="Fetch"
