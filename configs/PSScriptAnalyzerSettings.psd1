@{
    # Strict PSScriptAnalyzer settings for Yabe Windows PowerShell scripts.
    Severity = @('Error', 'Warning')

    ExcludeRules = @(
        # Ansible win_powershell injects $Ansible automatically at runtime
        'PSAvoidGlobalVars'
    )

    Rules = @{
        PSAvoidUsingCmdletAliases = @{
            Enable = $true
        }
        PSAvoidUsingPlainTextForPassword = @{
            Enable = $true
        }
        PSAvoidUsingConvertToSecureStringWithPlainText = @{
            Enable = $true
        }
        PSAvoidUsingInvokeExpression = @{
            Enable = $true
        }
        PSAvoidUsingEmptyCatchBlock = @{
            Enable = $true
        }
        PSUseDeclaredVarsMoreThanAssignments = @{
            Enable = $true
        }
        PSProvideCommentHelp = @{
            Enable = $false
        }
    }
}
