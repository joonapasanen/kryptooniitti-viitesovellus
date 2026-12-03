*** Settings ***
Resource          resource.robot
Suite Setup       Open And Configure Browser
Suite Teardown    Close Browser
Test Setup        Reset Database


*** Test Cases ***
Create And Modify Reference, Check Reference
    Create Book Reference    book1    First book    2024    Author One    Author Two

    Get Element Count    ul li    ==    1
    Reference Should Be Listed    book1
    Reference Should Be Listed    Author One
    Reference Should Be Listed    Author Two

    Click    xpath=//li[contains(., "book1")]//a
    Get Element Count    input[name="publisher"]    ==    1
    Get Element Count    input[name="journal"]    ==    0
    Fill Text    input[name="author"]    Modified Author
    Click    id=modify

    Reference Should Be Listed    Modified Author
    Reload
    Reference Should Be Listed    Modified Author

Modify Article Reference Fields
    Create Article Reference    article1    Article title    2024    Author One

    Click    xpath=//li[contains(., "article1")]//a
    Get Element Count    input[name="journal"]    ==    1
    Get Element Count    input[name="publisher"]    ==    0
    Get Element Count    input[name="pages_start"]    ==    1
    Get Element Count    input[name="pages_end"]    ==    1

    Fill Text    input[name="journal"]    Updated Journal
    Fill Text    input[name="volume"]    2
    Fill Text    input[name="pages_start"]    10
    Fill Text    input[name="pages_end"]    20
    Click    id=modify

    Reference Should Be Listed    article1
    Reload
    Reference Should Be Listed    article1