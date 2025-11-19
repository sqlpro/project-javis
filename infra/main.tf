terraform {
	required_providers {
		aws = {
			source  = "hashicorp/aws"
			version = "5.81.0"
		}
	}
}
provider "aws" {
	region = "ap-northeast-2"
}

resource "aws_iam_user" "transcribe_user" {
	name = "${local.name}-user"
}

resource "aws_iam_user_policy" "transcribe_policy" {
	name = "${local.name}-policy"
	user = aws_iam_user.transcribe_user.name
	policy = jsonencode({
		Version = "2012-10-17",
		Statement = [
			{
				Effect = "Allow",
				Action = [
					"transcribe:*",
					// "StartStreamTranscriptionWebSocket"
				],
				Resource = "*"
			}
		]
	})
}

resource "aws_iam_access_key" "transcribe_user_key" {
	user = aws_iam_user.transcribe_user.name
}

locals {
	name = "transcribe-cli"
}

